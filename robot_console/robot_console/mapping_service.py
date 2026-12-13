"""建图预设、传感器测量、航点速度和地图保存。"""
import math
import os
import re
import threading

from .console_control import ControlError
from .map_library import NAME_RE, SaveError


WAYPOINT_RE = re.compile(r'到达航点 (\d+)/(\d+)')
TOTAL_RE = re.compile(r'共 (\d+) 个航点')


class Waypoints:
    def __init__(self, cfg, node, procs, mapping, control):
        self.node = node
        self.procs = procs
        self.mapping = mapping
        self.control = control
        self._lock = threading.Lock()
        options = cfg.get('waypoints') or {}
        teleop = cfg.get('teleop') or {}
        self.minimum = float(options.get('min_speed', 0.1))
        maximum = float(options.get('max_speed', teleop.get('max_v', 5.0)))
        self.maximum = max(maximum, self.minimum)
        default = min(self.maximum, max(self.minimum, float(options.get('default_speed', 0.5))))
        self._speed = round(default, 2)
        recommended = options.get('recommended_v') or teleop.get('recommended_v') or [0.5, min(3.0, self.maximum)]
        self.low = min(self.maximum, max(self.minimum, float(recommended[0])))
        self.high = min(self.maximum, max(self.low, float(recommended[1])))

    def _validate(self, speed):
        if not (math.isfinite(speed) and self.minimum <= speed <= self.maximum):
            raise ControlError(400, 'waypoint_speed_invalid', lo=self.minimum, hi=self.maximum)
        return round(float(speed), 2)

    def start_speed(self, speed):
        with self._lock:
            if speed is not None:
                self._speed = self._validate(speed)
            return self._speed

    def publish(self, speed):
        if hasattr(self.node, 'set_waypoint_speed'):
            self.node.set_waypoint_speed(speed)

    def set_speed(self, speed):
        value = self._validate(speed)
        with self.control.manual():
            with self._lock:
                self._speed = value
            self.publish(value)
            return self.speed_status()

    def speed_status(self):
        with self._lock:
            speed = self._speed
        return {'speed': speed, 'min_speed': self.minimum, 'max_speed': self.maximum,
                'recommended_v': [self.low, self.high]}

    def progress(self):
        """从航点进程的日志里读进度："到达航点 3/10"、"超时"（waypoint_driver 打印的中文日志），并附带当前速度配置。"""
        wp = self.mapping.stacks.get('waypoints')
        s = self.procs.get(wp)
        speed_info = self.speed_status()
        if s is None or s.log_path is None:
            return {'done': 0, 'total': None, 'timeout': False, 'state': s.state() if s else 'idle',
                    'exit_code': s.exit_code if s else None, **speed_info}
        text = self.procs.log_end(wp)
        hits = WAYPOINT_RE.findall(text)
        total = TOTAL_RE.findall(text)
        done, n = (int(hits[-1][0]), int(hits[-1][1])) if hits else (0, int(total[-1]) if total else None)
        return {'done': done, 'total': n, 'timeout': '超时' in text, 'state': s.state(),
                'exit_code': s.exit_code, **speed_info}


class MappingService:
    def __init__(self, cfg, node, procs, mapping, teleop, library, playback, control, sensor_profiles, slam_configs):
        self.mapping = mapping
        self.node = node
        self.procs = procs
        self.teleop = teleop
        self.library = library
        self.playback = playback
        self.control = control
        self.sensor_profiles = sensor_profiles
        self.slam_configs = slam_configs
        self.presets = cfg['presets']
        self.options = cfg['mapping']
        self.sim_name = mapping.stacks.get('sim')
        self.waypoints = Waypoints(cfg, node, procs, mapping, control)

    def measure_sensor(self, bag):
        """Make sure the facts the SLAM configuration derives values from (rings, scan rate, points per scan)
        are measured for the sensor profile of `bag`. A failed measurement only means no derived values."""
        if self.slam_configs is None or not bag:
            return
        try:
            return self.sensor_profiles.facts(bag, self.slam_configs.facts)
        except Exception as e:      # a broken bag must not block the page or the start
            self.node.get_logger().warn(f'sensor facts of {bag} not measured: {e}')

    def slam_preset(self, stack, bag):
        """The preset the SLAM would start with: the sensor profile of the bag, else the simulated robot."""
        return self.playback.slam_start_args(stack, bag)[0] if bag else None

    def preset_args(self, name, preset):
        """决定这次启动用哪个预设、要追加哪些参数。

        - 网页指定了预设：用它（必须是 mapping_presets.yaml 里有的）
        - 没指定、启动的是仿真：用默认预设
        - 没指定、启动的是别的进程：沿用正在运行的仿真的预设（建图、航点要和场景配套）
        """
        if preset is None:
            if name == self.sim_name:
                preset = self.options.get('default_preset')
            else:
                sim = self.procs.get(self.sim_name)
                preset = sim.preset if sim is not None and sim.state() == 'running' else None
        if preset is None:
            return None, []
        if preset not in self.presets:
            raise ControlError(404, 'preset_not_found', name=preset)
        if name == self.mapping.stacks.get('waypoints'):
            sim = self.procs.get(self.sim_name)
            live_preset = sim.preset if sim is not None and sim.state() == 'running' else preset
            if (self.presets[preset].get('waypoints') is False or
                    self.presets.get(live_preset, {}).get('waypoints') is False):
                raise ControlError(409, 'import_waypoints_unavailable')
        return preset, self.presets[preset]['args'].get(name, [])

    def list_presets(self):
        return [{'name': n, 'label': p['label'], 'description': p['description'],
                 'custom': p.get('custom', False), 'waypoints': p.get('waypoints', True),
                 'spawn': p.get('spawn')} for n, p in list(self.presets.items())]

    def save(self, name):
        # 保存在后台进行（存大地图要十几秒），进度在建图状态的 save 字段里
        try:
            with self.control.restart_lock:
                if self.control.restarting.is_set():
                    raise ControlError(409, 'console_restarting')
                self.library.start_save(name)
        except SaveError as e:
            raise ControlError(409 if e.code in ('map_exists', 'save_busy') else 400, e.code, **e.params)
        return self.library.status()

    def preview_path(self, name):
        if not NAME_RE.match(name):
            raise ControlError(400, 'invalid_map_name', name=name)
        path = os.path.join(self.library.map_dir(name), 'figures', '2d', 'map_preview.png')
        if not os.path.exists(path):
            path = os.path.join(self.library.map_dir(name), 'map_preview.png')  # 兼容旧地图
        if not os.path.exists(path):
            raise ControlError(404, 'map_not_found', name=name)
        return path

    def snapshot(self):
        ms = self.mapping.status()
        ms['waypoints'] = self.waypoints.progress()
        ms['teleop'] = self.teleop.status()
        ms['save'] = self.library.status()
        if ms.get('save_mode') == 'dump':
            ms['dump_ready'] = self.library.dump_ready(ms['slam'])
        ms['playback'] = self.playback.status()
        return ms
