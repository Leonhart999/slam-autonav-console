"""用临时文件、虚拟进程和同步屏障验证停止路径，不向 ROS 派发指令。"""
from concurrent.futures import ThreadPoolExecutor
import json
import threading
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from robot_console import main
from robot_console.batch import BatchError, BatchRunner
from robot_console.experiments import Aborted, BatchGate, RunFailed
from robot_console.nav_batch import NavBatchError
from robot_console.nav_mission import NavMission, NavMissionEstopError
from robot_console.ros_node import ConsoleNode
from robot_console.stopping import StopCoordinator


@pytest.fixture
def mission(tmp_path):
    node = Mock()
    node.sim_now.return_value = 1.0
    nav = Mock()
    nav.robot_pose.return_value = nav.clearance.return_value = None
    instance = NavMission(node, nav, {'runs_dir': str(tmp_path)})
    with patch.object(instance, '_figures'):
        yield instance
        instance.stop()


def test_estop_request_does_not_wait_for_archive_lock(mission):
    # 同一线程持有 RLock 不足以检测阻塞。
    with ThreadPoolExecutor(1) as pool:
        with mission.lock:
            ticket = pool.submit(mission.request_estop).result(timeout=2)
        assert ticket == 1
        mission.finish_estop(ticket)


def test_old_epoch_cannot_dispatch_after_stop_completes(mission):
    epoch = mission.admit()
    mission.estop()
    with pytest.raises(NavMissionEstopError):
        mission.start([(1, 2, 0)], {}, lambda: 1, epoch=epoch)
    mission.nav.send_goal.assert_not_called()


def test_second_csv_failure_closes_first_file_and_does_not_dispatch(mission):
    opened = []

    def open_or_fail(path, *args, **kwargs):
        if path.name == 'track.csv':
            raise OSError('disk full')
        stream = open(path, *args, **kwargs)
        opened.append(stream)
        return stream

    with patch('robot_console.nav_mission.open', side_effect=open_or_fail), pytest.raises(OSError):
        mission.start([(1, 2, 0)], {}, lambda: 1)
    assert opened and all(stream.closed for stream in opened)
    assert mission.status()['state'] == 'failed'
    mission.nav.send_goal.assert_not_called()


def test_slow_failing_sample_does_not_block_callback_or_falsify_success(mission):
    mission.start([(1, 2, 0)], {}, lambda: 1)
    entered, release = threading.Event(), threading.Event()

    def fail(row):
        entered.set()
        assert release.wait(4)
        raise OSError('disk full')

    stream, _ = mission.files['track']
    mission.files['track'] = (stream, SimpleNamespace(writerow=fail))
    with ThreadPoolExecutor(1) as pool:
        try:
            tick = pool.submit(mission._tick)
            assert entered.wait(2)
            tick.result(timeout=1)
        finally:
            release.set()
    mission.stop('finished')
    record = json.loads((mission.m['dir'] / 'run.json').read_text())
    assert record['state'] == 'failed'
    assert record['recording_error'] == mission.status()['recording_error'] == 'disk full'


def test_final_archive_failure_is_visible_and_releases_stop_ticket(mission):
    mission.start([(1, 2, 0)], {}, lambda: 1)
    with patch.object(mission, '_write', side_effect=OSError('archive unavailable')):
        mission.estop()
    assert mission.status()['recording_error'] == 'archive unavailable'
    assert mission.admit() == 1
    assert not mission.files


def test_teleop_failure_still_stops_goals_stacks_tasks_and_plugins(mission):
    teleop, procs, tasks, plugins = Mock(), Mock(), Mock(), Mock()
    procs.status.return_value = [{'name': 'nav', 'state': 'running'}]
    teleop.lock.side_effect = OSError('publisher')
    stops = StopCoordinator(mission, teleop, mission.nav, mission.node, procs, BatchGate())
    with pytest.raises(OSError, match='publisher'):
        stops.stop('interrupt', interrupt_tasks=tasks, cancel_plugins=plugins)
    for callback in (mission.node.estop, mission.nav.cancel_goal, tasks, plugins):
        callback.assert_called_once()
    procs.request_stop.assert_called_once_with('nav')
    assert mission.admit() == 1


def test_failed_cancel_client_does_not_skip_other_actions():
    node = Mock(_lock=threading.Lock(), _zero_duration=1)
    bad, good = Mock(), Mock()
    bad.call_async.side_effect = RuntimeError('client')
    node._cancel_clients = {'first': bad, 'second': good}
    with pytest.raises(RuntimeError, match='client'):
        ConsoleNode.estop(node)
    node._cmd_pub.publish.assert_called_once()
    good.call_async.assert_called_once()


def test_restart_callback_not_stranded_by_cleanup_failure():
    from test_console_restart import ConsoleRestartTests
    case = ConsoleRestartTests()
    case.setUp()
    try:
        with patch.object(case.teleop, 'lock', side_effect=RuntimeError('publisher')):
            with pytest.raises(RuntimeError, match='publisher'):
                case.routes['/api/restart', ('POST',)]()
        assert case.restart_called.wait(2)
        assert case.node.estop_calls == 1
    finally:
        case.tearDown()


def test_shutdown_steps_and_executor_exit_are_supervised():
    first, second = Mock(side_effect=OSError('archive')), Mock()
    main._cleanup([('archive', first), ('stacks', second)])
    second.assert_called_once()
    server = SimpleNamespace(should_exit=False)
    executor = Mock()
    executor.spin.side_effect = OSError('callback')
    main._spin(executor, server, threading.Event())
    assert server.should_exit


def make_runner(tmp_path, gate=None):
    cfg = {'presets': {'office': {'args': {}}}, 'mapping': {'runs_dir': str(tmp_path)}}
    mapping = Mock(stacks={'sim': 'sim', 'waypoints': 'wp', 'slam': 'slam'})
    procs = Mock()
    procs.get.return_value.state.return_value = 'idle'
    return BatchRunner(cfg, Mock(), procs, mapping, Mock(), Mock(), gate=gate)


def test_abort_while_initial_batch_record_is_blocked(tmp_path):
    gate = BatchGate()
    runner = make_runner(tmp_path, gate)
    entered, release = threading.Event(), threading.Event()
    write = runner._write

    def delayed_write():
        entered.set()
        assert release.wait(5)
        write()

    with patch.object(runner, '_write', delayed_write), ThreadPoolExecutor(1) as pool:
        pending = pool.submit(runner.start, 'office', 'slam', 1)
        try:
            assert entered.wait(2)
            with pytest.raises(NavBatchError, match='batch_running'):
                with gate.reserve(make_runner(tmp_path), NavBatchError):
                    pytest.fail('two experiments acquired the same resources')
            with gate.stopping('estop'):
                assert runner.abort_evt.is_set()
        finally:
            release.set()
        with pytest.raises(BatchError, match='navigation_estop'):
            pending.result(2)
    assert not gate.running() and runner.thread is None
    assert runner.status()['state'] == 'canceled'
    runner.procs.start.assert_not_called()


def test_cancel_during_settle_prevents_waypoint_start(tmp_path):
    runner = make_runner(tmp_path)
    runner.batch = {'preset': 'office', 'slam': 'slam', 'runs': []}
    runner._wait = Mock()
    runner._cleanup = Mock(return_value=[])
    runner._write = Mock()
    with patch.object(runner.abort_evt, 'wait', return_value=True), pytest.raises(Aborted):
        runner._one(1)
    assert [c.args[0] for c in runner.procs.start.call_args_list] == ['sim', 'slam']


def test_cancel_before_launch_prevents_spawn(tmp_path):
    runner = make_runner(tmp_path)
    spawned = []

    def prepare(*args, before_launch):
        runner.abort_evt.set()
        before_launch()
        spawned.append(args)

    runner.procs.start.side_effect = prepare
    with pytest.raises(Aborted):
        runner._start('wp', 'office')
    assert not spawned


def test_run_failure_keeps_exit_code_separate_from_reason():
    for reason in ('waypoints_failed', 'slam_exited', 'nav_exited'):
        error = RunFailed(reason, code=17)
        assert error.code == reason and error.params == {'code': 17}


@pytest.mark.parametrize('values', [{'n': True}, {'n': 2.9}, {'save_maps': 'false'}, {'speed': True}])
def test_strict_mapping_batch_arguments(tmp_path, values):
    runner = make_runner(tmp_path)
    with pytest.raises(BatchError, match='batch_invalid'):
        runner.start('office', 'slam', **{'n': 1, **values})
    assert not runner.gate.running()


def test_manual_registration_excludes_batch_but_does_not_block_stop(tmp_path):
    gate = BatchGate()
    with gate.manual(RuntimeError):
        with pytest.raises(BatchError, match='batch_busy'):
            with gate.reserve(make_runner(tmp_path), BatchError):
                pytest.fail('manual operation was not protected')
        with gate.stopping('interrupt'):
            with pytest.raises(RuntimeError, match='navigation_estop'):
                with gate.manual(RuntimeError):
                    pytest.fail('stop was bypassed')
