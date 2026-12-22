"""Read-only graph and one on-demand subscription, isolated from the control loop.

Bound all graph lists and message trees. No robot-command publishers, service clients or action goals.
stdin/stdout JSON-lines protocol; the worker expires without a UI heartbeat.
"""
import json
from itertools import islice
import math
import os
import queue
import signal
import sys
import threading
import time
from collections import deque
from collections.abc import Mapping, Sequence

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from rclpy.signals import SignalHandlerOptions
from rclpy.action.graph import (get_action_names_and_types,
    get_action_client_names_and_types_by_node, get_action_server_names_and_types_by_node)
from rosidl_runtime_py.utilities import get_message

MAX_RESOURCES = 1500


def bounded_message(value, depth=0, budget=None):
    """JSON safe, without materializing large ROS image/scan sequences."""
    budget = [600] if budget is None else budget
    budget[0] -= 1
    if budget[0] < 0 or depth > 6:
        return '…已截断'
    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else str(value)
    if isinstance(value, str):
        return value[:512] + ('…' if len(value) > 512 else '')
    if hasattr(value, 'get_fields_and_field_types'):
        return {key: bounded_message(getattr(value, key), depth+1, budget)
                for key in list(value.get_fields_and_field_types())[:32]}
    if isinstance(value, Mapping):
        return {str(key)[:128]: bounded_message(item, depth+1, budget)
                for key, item in islice(value.items(), 32)}
    if isinstance(value, Sequence) or hasattr(value, '__len__') and hasattr(value, '__getitem__'):
        length = len(value)
        return dict(length=length, items=[bounded_message(value[i], depth+1, budget)
                                        for i in range(min(length, 16))], truncated=length > 16)
    return str(value)[:512]


def full_name(name, namespace):
    return namespace.rstrip('/') + '/' + name


class Monitor(Node):
    def __init__(self):
        super().__init__(f'fanmao_monitor_{os.getpid()}', enable_rosout=False, start_parameter_services=False)
        self.resources = []
        self.nodes = []
        self.graph_at = 0
        self.graph_mono = 0
        self.graph_error = ''
        self.truncated = False
        self.subscription = None
        self.selection = None
        self.selection_type = ''
        self.sample_error = ''
        self.arrivals = deque(maxlen=6000)
        self.trend = deque(maxlen=60)
        self.count = 0
        self.received_at = None
        self.received_mono = None
        self.message = None
        self.encode_at = 0
        self.trend_at = time.monotonic()
        self.closed = False
        self.requests = queue.Queue(maxsize=8)
        self.last_request = time.monotonic()
        threading.Thread(target=self.read_input, daemon=True).start()

    def read_input(self):
        while not self.closed:
            line = sys.stdin.readline(4097)
            if not line:
                self.closed = True
                break
            try:
                if len(line) > 4096: raise ValueError('请求过长')
                self.requests.put_nowait(json.loads(line))
            except (ValueError, queue.Full):
                self.closed = True

    def refresh(self):
        resources = []
        try:
            self.nodes = sorted(set(self.get_node_names_and_namespaces()))[:MAX_RESOURCES]
            for name, namespace in self.nodes:
                resources.append(dict(kind='node', name=full_name(name, namespace), types=[],
                                      publishers=None, subscribers=None))
            for kind, entries in (
                    ('topic', self.get_topic_names_and_types()),
                    ('service', self.get_service_names_and_types()),
                    ('action', get_action_names_and_types(self))):
                for name, types in sorted(entries)[:MAX_RESOURCES]:
                    resources.append(dict(kind=kind, name=name, types=types[:8],
                        publishers=self.count_publishers(name) if kind == 'topic' else None,
                        subscribers=self.count_subscribers(name) if kind == 'topic' else None))
            self.truncated = len(resources) > MAX_RESOURCES
            self.resources = resources[:MAX_RESOURCES]
            self.graph_at = int(time.time()*1000)
            self.graph_error = ''
        except Exception as exc:
            self.graph_error = f'ROS 目录刷新失败：{exc}'[:512]
        self.graph_mono = time.monotonic()

    def select(self, selection):
        if selection == self.selection:
            return
        if self.subscription is not None:
            self.destroy_subscription(self.subscription)
            self.subscription = None
        self.selection = selection
        self.selection_type = ''
        self.sample_error = ''
        self.arrivals.clear()
        self.trend.clear()
        self.count = 0
        self.received_at = self.received_mono = self.message = None
        self.encode_at = 0
        if not selection or selection.get('kind') != 'topic':
            return
        resource = next((item for item in self.resources if item['kind'] == 'topic'
                         and item['name'] == selection['name']), None)
        if not resource:
            self.sample_error = '该话题已不在当前目录中'
            return
        if len(resource['types']) != 1:
            self.sample_error = '话题存在多个消息类型，无法安全订阅'
            return
        self.selection_type = resource['types'][0]
        try:
            message_type = get_message(self.selection_type)
            # BEST_EFFORT + VOLATILE interoperates with sensor and reliable streams;
            # no historical transient-local image/map payload is requested.
            qos = QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT,
                             durability=DurabilityPolicy.VOLATILE)
            self.subscription = self.create_subscription(message_type, selection['name'], self.on_message, qos)
        except Exception as exc:
            self.sample_error = f'无法订阅，请检查消息类型是否已安装：{exc}'[:512]

    def on_message(self, message):
        now = time.monotonic()
        self.arrivals.append(now)
        self.count += 1
        self.received_at = int(time.time()*1000)
        self.received_mono = now
        if now-self.encode_at >= .2:
            try:
                self.message = bounded_message(message)
                self.sample_error = ''
            except Exception as exc:
                self.sample_error = f'消息摘要失败：{exc}'[:512]
            self.encode_at = now

    def rate(self):
        now = time.monotonic()
        samples = [stamp for stamp in self.arrivals if now-stamp <= 2]
        if len(samples) < 2: return 0.0
        return round((len(samples)-1)/max(.001, samples[-1]-samples[0]), 2)

    def detail(self):
        if not self.selection: return None
        kind, name = self.selection['kind'], self.selection['name']
        resource = next((item for item in self.resources if item['kind'] == kind and item['name'] == name), None)
        if not resource: return None
        endpoints, relations = [], []
        error = ''
        try:
            if kind == 'topic':
                for role, items in (('发布者', self.get_publishers_info_by_topic(name)),
                                    ('订阅者', self.get_subscriptions_info_by_topic(name))):
                    for item in items[:100]:
                        qos = item.qos_profile
                        endpoints.append(dict(node=full_name(item.node_name, item.node_namespace), role=role,
                            qos=dict(reliability=qos.reliability.name, durability=qos.durability.name,
                                     history=qos.history.name, depth=qos.depth)))
            elif kind == 'node':
                namespace, _, node_name = name.rpartition('/')
                namespace = namespace or '/'
                for relation_kind, role, query in (
                        ('topic', '发布', self.get_publisher_names_and_types_by_node),
                        ('topic', '订阅', self.get_subscriber_names_and_types_by_node),
                        ('service', '服务端', self.get_service_names_and_types_by_node),
                        ('service', '客户端', self.get_client_names_and_types_by_node),
                        ('action', '服务端', lambda n, ns: get_action_server_names_and_types_by_node(self, n, ns)),
                        ('action', '客户端', lambda n, ns: get_action_client_names_and_types_by_node(self, n, ns))):
                    for relation_name, types in query(node_name, namespace)[:100]:
                        relations.append(dict(kind=relation_kind, name=relation_name, types=types[:8], role=role))
            else:
                queries = ((self.get_service_names_and_types_by_node, '服务端'),
                           (self.get_client_names_and_types_by_node, '客户端')) if kind == 'service' else (
                    (lambda n, ns: get_action_server_names_and_types_by_node(self, n, ns), '服务端'),
                    (lambda n, ns: get_action_client_names_and_types_by_node(self, n, ns), '客户端'))
                for node_name, namespace in self.nodes[:200]:
                    for query, role in queries:
                        if any(item[0] == name for item in query(node_name, namespace)):
                            endpoints.append(dict(node=full_name(node_name, namespace), role=role))
        except Exception as exc:
            error = f'关联查询未完成（节点可能已退出）：{exc}'[:512]
        return dict(resource=resource, endpoints=endpoints[:200], relations=relations[:600], error=error)

    def snapshot(self):
        now = time.monotonic()
        if now-self.trend_at >= .5:
            self.trend.append(dict(time=int(time.time()*1000), hz=self.rate()))
            self.trend_at = now
        sample = None
        if self.selection and self.selection['kind'] == 'topic':
            sample = dict(topic=self.selection['name'], type=self.selection_type, receivedAt=self.received_at,
                          ageMs=round((now-self.received_mono)*1000) if self.received_mono is not None else None,
                          count=self.count, hz=self.rate(), trend=list(self.trend), message=self.message,
                          error=self.sample_error)
        return dict(capturedAt=int(time.time()*1000), graphAt=self.graph_at,
                    domainId=int(os.environ.get('ROS_DOMAIN_ID', '0')), resources=self.resources,
                    detail=self.detail(), sample=sample, truncated=self.truncated, error=self.graph_error)

    def poll(self):
        if time.monotonic()-self.last_request > 12:
            self.closed = True
        try:
            request = self.requests.get_nowait()
        except queue.Empty:
            return
        self.last_request = time.monotonic()
        request_id = request.get('id') if isinstance(request, dict) else None
        try:
            if not isinstance(request, dict) or request.get('method') != 'snapshot':
                raise ValueError('只支持只读监视快照')
            selection = request.get('selection')
            if selection is not None and (not isinstance(selection, dict)
                    or selection.get('kind') not in ('node', 'topic', 'service', 'action')
                    or not isinstance(selection.get('name'), str) or len(selection['name']) > 256):
                raise ValueError('无效资源标识')
            if request.get('refresh') or time.monotonic()-self.graph_mono >= 3:
                self.refresh()
            self.select(selection)
            result = dict(id=request_id, result=self.snapshot())
        except Exception as exc:
            result = dict(id=request_id, error=str(exc)[:512])
        print(json.dumps(result, ensure_ascii=False, allow_nan=False), flush=True)


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = Monitor()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: setattr(node, 'closed', True))
    try:
        while rclpy.ok() and not node.closed:
            rclpy.spin_once(node, timeout_sec=.02)
            node.poll()
    finally:
        node.select(None)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
