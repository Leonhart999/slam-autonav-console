"""Reproducible ROS CLI rendering and append-only panel session logs."""

from datetime import datetime
import json
from pathlib import Path
import shlex
import threading


def _payload(payload):
    text = json.dumps(
        payload,
        ensure_ascii=False,
        separators=(',', ':'),
    )
    return shlex.quote(text)


def service_call(service_name, service_type, payload):
    return (
        f'ros2 service call {service_name} {service_type} '
        f'{_payload(payload)}'
    )


def topic_pub_once(topic_name, message_type, payload):
    return (
        f'ros2 topic pub --once {topic_name} {message_type} '
        f'{_payload(payload)}'
    )


def action_send_goal(action_name, action_type, payload, feedback=False):
    command = (
        f'ros2 action send_goal {action_name} {action_type} '
        f'{_payload(payload)}'
    )
    return f'{command} --feedback' if feedback else command


def parameter_set(node_name, parameter_name, value):
    return (
        f'ros2 param set {node_name} {parameter_name} '
        f'{shlex.quote(str(value))}'
    )


class CommandJournal:
    """Thread-safe append-only text journal with graceful file fallback."""

    def __init__(self, directory='/tmp/mower_panel_logs', now=None):
        created_at = now or datetime.now().astimezone()
        self.lock = threading.Lock()
        self.path = None
        try:
            root = Path(directory)
            root.mkdir(parents=True, exist_ok=True)
            filename = created_at.strftime(
                'mower_panel_%Y%m%d_%H%M%S_%f.log'
            )
            self.path = root / filename
            self.path.touch(exist_ok=True)
        except OSError:
            self.path = None

    def append(self, level, message, now=None):
        timestamp = (now or datetime.now().astimezone()).isoformat(
            timespec='seconds'
        )
        rendered = f'[{timestamp}] [{str(level).upper()}] {message}'
        if self.path is not None:
            try:
                with self.lock:
                    with self.path.open('a', encoding='utf-8') as stream:
                        stream.write(rendered + '\n')
            except OSError:
                self.path = None
        return rendered
