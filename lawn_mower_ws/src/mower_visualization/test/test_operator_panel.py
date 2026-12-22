import os
import queue

from PyQt5.QtWidgets import QApplication
import pytest

from mower_visualization.operator_panel import MowerTaskWindow


class StubNode:
    def __init__(self):
        self.events = queue.Queue()
        self.calls = []
        self.state = {
            'task_id': '—', 'lawn_id': '—', 'state': 'IDLE',
            'message': 'ready', 'coverage': 0.0, 'battery': 1.0,
            'current_segment': 0, 'total_segments': 0,
            'pause_count': 0, 'return_count': 0,
            'blade_requested': False, 'safety': '正常',
            'proximity': 'CLEAR', 'active': False,
            'navigation_backend': 'deterministic',
            'navigation_state': 'IDLE', 'replan_count': 0,
            'recovery_count': 0, 'obstacle_stop_count': 0,
            'blocked_duration': 0.0, 'skipped_segment_count': 0,
            'voice_enabled': False, 'voice_state': 'IDLE',
            'voice_backend': 'log', 'voice_event': '—',
            'voice_queue': 0, 'voice_error': '',
            'product_profile': 'generic', 'model_name': 'Generic',
            'hardware_summary': 'differential',
            'cutting_width_hardware': 0.42,
        }

    def snapshot(self):
        return dict(self.state)

    def log(self, message, level='info'):
        self.events.put(f'[{level.upper()}] {message}')

    def request_coverage_plan(self, values):
        self.calls.append(('plan', values))

    def inject_battery(self, percentage):
        self.calls.append(('battery', percentage))

    def __getattr__(self, name):
        return lambda *args, **kwargs: self.calls.append(
            (name, args, kwargs)
        )


@pytest.fixture(scope='module')
def application():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    return QApplication.instance() or QApplication([])


@pytest.fixture
def panel(application):
    node = StubNode()
    window = MowerTaskWindow(node)
    window.timer.stop()
    yield window, node
    window.close()
    application.processEvents()


def test_injection_tab_and_safety_gate(panel):
    window, _node = panel
    assert window.tabs.count() == 3
    assert window.tabs.tabText(1) == '测试注入'
    assert window.tabs.tabText(2) == '硬件配置'
    assert not any(
        button.isEnabled() for button in window.safety_trigger_buttons
    )

    window.safety_ack.setChecked(True)

    assert all(
        button.isEnabled() for button in window.safety_trigger_buttons
    )


def test_coverage_request_converts_overlap_percentage(panel):
    window, node = panel
    window.plan_overlap.setValue(15.0)

    window.request_coverage_plan()

    name, values = node.calls[-1]
    assert name == 'plan'
    assert values['min_x'] == -4.0
    assert values['max_y'] == 3.0
    assert values['overlap_ratio'] == 0.15
    assert values['cutting_width'] == 0.42


def test_battery_preset_updates_field_and_injects(panel):
    window, node = panel

    window.apply_battery_preset(19.0)

    assert window.injected_battery.value() == 19.0
    assert node.calls[-1] == ('battery', 19.0)


def test_log_monitor_copies_and_clears_view(panel, application):
    window, _node = panel
    window.event_log.setPlainText(
        '[COMMAND] 注入电量\n'
        '$ ros2 service call /mower/set_battery example/srv/SetBattery'
    )

    window.copy_log_to_clipboard()

    assert 'ros2 service call /mower/set_battery' in (
        application.clipboard().text()
    )
    window.clear_log_view()
    assert window.event_log.toPlainText() == ''


def test_hardware_profile_updates_model_and_cutting_width(panel):
    window, node = panel
    node.state.update({
        'product_profile': 'orion_x7',
        'model_name': 'Orion X7 compatible profile',
        'hardware_summary': 'AWD / FIXED / 20V 10Ah',
        'cutting_width_hardware': 0.35,
    })

    window.refresh()

    assert 'Orion X7' in window.model_value.text()
    assert window.cutting_width.value() == pytest.approx(0.35)
    assert window.plan_cutting_width.value() == pytest.approx(0.35)
    assert window.hardware_profile_selector.currentText() == (
        'Orion X7 产品对标'
    )


def test_hardware_profile_list_generates_restart_command(panel, application):
    window, node = panel
    window.hardware_profile_selector.setCurrentText('Orion X7 研究增强')

    assert '激光雷达' in window.hardware_profile_summary.text()
    assert window.hardware_launch_command.text().endswith(
        'mower_model:=orion_x7_research'
    )

    window.copy_hardware_launch_command()

    assert application.clipboard().text().endswith(
        'mower_model:=orion_x7_research'
    )
    assert node.calls[-1][0] == 'log_command'


def test_scenario_runs_fault_and_automatic_recovery(panel):
    window, node = panel
    window.scenario_selector.setCurrentIndex(0)

    window.start_scenario()

    assert window.scenario_sequence.active
    assert not window.scenario_start_button.isEnabled()
    assert window.scenario_cancel_button.isEnabled()
    assert not any(
        button.isEnabled() for button in window.sensor_injection_buttons
    )
    assert ('inject_switch', ('obstacle', True), {}) in node.calls

    window.scenario_sequence.deadline = 0.0
    window.refresh()

    assert not window.scenario_sequence.active
    assert ('inject_switch', ('obstacle', False), {}) in node.calls
    assert window.scenario_start_button.isEnabled()
    assert all(
        button.isEnabled() for button in window.sensor_injection_buttons
    )
    assert '已完成' in window.scenario_status.text()


def test_scenario_cancel_sends_recovery(panel):
    window, node = panel
    labels = [
        window.scenario_selector.itemText(index)
        for index in range(window.scenario_selector.count())
    ]
    window.scenario_selector.setCurrentIndex(labels.index('RTK短时失锁'))

    window.start_scenario()
    window.cancel_scenario()

    assert ('inject_switch', ('rtk', False), {}) in node.calls
    assert ('inject_switch', ('rtk', True), {}) in node.calls
    assert not window.scenario_sequence.active
    assert '已取消' in window.scenario_status.text()


def test_closing_panel_recovers_active_scenario(panel):
    window, node = panel
    labels = [
        window.scenario_selector.itemText(index)
        for index in range(window.scenario_selector.count())
    ]
    window.scenario_selector.setCurrentIndex(
        labels.index('相机短时断流')
    )

    window.start_scenario()
    window.close()

    assert ('inject_switch', ('camera', False), {}) in node.calls
    assert ('inject_switch', ('camera', True), {}) in node.calls
    assert not window.scenario_sequence.active
