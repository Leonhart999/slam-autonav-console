import ast
import inspect
import json
import shlex

from warehouse_robot_visualization.operator_panel import (
    OperatorNode,
    ros2_action_send_goal_command,
    ros2_service_call_command,
    ros2_topic_pub_command,
)


def test_builds_copyable_apply_fault_command():
    command = ros2_service_call_command(
        '/fault_injector/apply',
        'warehouse_robot_interfaces/srv/ApplyFault',
        {
            'fault_type': 'battery_low',
            'value': 0.1,
            'duration_sec': 5.0,
        },
    )

    assert command == (
        'ros2 service call /fault_injector/apply '
        'warehouse_robot_interfaces/srv/ApplyFault '
        "'{\"fault_type\": \"battery_low\", \"value\": 0.1, "
        "\"duration_sec\": 5.0}'"
    )


def test_shell_quotes_text_fields_in_service_request():
    command = ros2_service_call_command(
        '/warehouse/transport_fault/apply',
        'warehouse_robot_interfaces/srv/ApplyTransportFault',
        {
            'target': "scan' raw",
            'fault_type': 'drop',
        },
    )

    arguments = shlex.split(command)

    assert arguments[:5] == [
        'ros2',
        'service',
        'call',
        '/warehouse/transport_fault/apply',
        'warehouse_robot_interfaces/srv/ApplyTransportFault',
    ]
    assert json.loads(arguments[5]) == {
        'target': "scan' raw",
        'fault_type': 'drop',
    }


def test_builds_copyable_mission_action_command_with_feedback():
    goal = {
        'pickup': {'x': -4.7, 'y': 0.95, 'theta': 0.0},
        'dropoff': {'x': 4.8, 'y': 3.1, 'theta': 3.142},
        'charger': {'x': -5.0, 'y': -3.1, 'theta': 0.0},
    }

    command = ros2_action_send_goal_command(
        '/warehouse/execute_mission',
        'warehouse_robot_interfaces/action/ExecuteMission',
        goal,
    )
    arguments = shlex.split(command)

    assert arguments[:5] == [
        'ros2',
        'action',
        'send_goal',
        '/warehouse/execute_mission',
        'warehouse_robot_interfaces/action/ExecuteMission',
    ]
    assert json.loads(arguments[5]) == goal
    assert arguments[6] == '--feedback'


def test_builds_copyable_one_shot_topic_command():
    message = {
        'header': {'frame_id': 'map'},
        'pose': {'pose': {'position': {'x': 1.0, 'y': -2.0}}},
    }

    command = ros2_topic_pub_command(
        '/initialpose',
        'geometry_msgs/msg/PoseWithCovarianceStamped',
        message,
    )
    arguments = shlex.split(command)

    assert arguments[:6] == [
        'ros2',
        'topic',
        'pub',
        '--once',
        '/initialpose',
        'geometry_msgs/msg/PoseWithCovarianceStamped',
    ]
    assert json.loads(arguments[6]) == message


def test_all_service_calls_supply_copyable_command_metadata():
    tree = ast.parse(inspect.getsource(OperatorNode))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == '_call_service'
    ]

    assert len(calls) == 13
    assert all(len(call.args) == 6 for call in calls)


def test_action_and_topic_button_operations_log_their_commands():
    tree = ast.parse(inspect.getsource(OperatorNode))
    functions = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
    }

    for function_name in ('send_mission', 'set_initial_pose'):
        logged_calls = [
            node
            for node in ast.walk(functions[function_name])
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == '_log_ros_command'
        ]
        assert len(logged_calls) == 1
