from datetime import datetime, timezone

from mower_visualization.command_log import (
    CommandJournal,
    action_send_goal,
    parameter_set,
    service_call,
    topic_pub_once,
)


def test_ros_commands_use_replayable_json_payloads():
    assert service_call(
        '/mower/set_battery',
        'mower_interfaces/srv/SetBattery',
        {'percentage': 0.19},
    ) == (
        "ros2 service call /mower/set_battery "
        "mower_interfaces/srv/SetBattery '{\"percentage\":0.19}'"
    )
    assert topic_pub_once(
        '/emergency_stop', 'std_msgs/msg/Bool', {'data': True}
    ).endswith("std_msgs/msg/Bool '{\"data\":true}'")
    assert action_send_goal(
        '/mower/task', 'example/action/Task', {'enabled': True}, True
    ).endswith("'{\"enabled\":true}' --feedback")
    assert parameter_set('/mower_voice', 'volume', 0.6) == (
        'ros2 param set /mower_voice volume 0.6'
    )


def test_command_journal_persists_timestamped_entries(tmp_path):
    now = datetime(2026, 8, 19, 14, 30, tzinfo=timezone.utc)
    journal = CommandJournal(tmp_path, now=now)

    rendered = journal.append('command', '$ ros2 node list', now=now)

    assert journal.path is not None
    assert journal.path.name == 'mower_panel_20260819_143000_000000.log'
    assert rendered == (
        '[2026-08-19T14:30:00+00:00] [COMMAND] $ ros2 node list'
    )
    assert journal.path.read_text(encoding='utf-8') == rendered + '\n'
