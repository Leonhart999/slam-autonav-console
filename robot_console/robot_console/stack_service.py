"""监控页和建图页的进程启停、互斥及日志。"""
from contextlib import nullcontext
from functools import partial

from .console_control import ControlError, require_stack
from .process_manager import StackClosing, StackRunning
from .slam_config import SlamConfigError


class StackService:
    def __init__(self, procs, control, maps, playback, nav_name, navdata):
        self.procs = procs
        self.control = control
        self.maps = maps
        self.playback = playback
        self.sim_name = maps.sim_name
        self.nav_name = nav_name
        self.navdata = navdata

    def start(self, name, preset=None, origin=None, bag=None, speed=None):
        mapping = self.maps.mapping
        slam_configs = self.maps.slam_configs
        s = require_stack(self.procs, name)
        controlled = name in (self.sim_name, 'sim_gui', self.nav_name, mapping.stacks.get('waypoints'),
                              *mapping.profiles)
        epoch = self.control.admit() if controlled else None
        if s.page_only:
            raise ControlError(409, 'stack_page_only', name=name)
        if self.control.restarting.is_set():
            raise ControlError(409, 'console_restarting', name=name)
        # the simulation and bag playback both drive /clock and the SLAM inputs: only one at a time
        if name in self.playback.sim_stacks and self.playback.player_active():
            raise ControlError(409, 'playback_running', name=self.playback.stack)
        preset, extra = self.maps.preset_args(name, preset)
        extra = list(extra)
        is_waypoints = name == mapping.stacks.get('waypoints')
        wp_start_speed = None
        if is_waypoints:
            wp_start_speed = self.maps.waypoints.start_speed(speed)
            extra.extend(['-p', f'max_speed:={wp_start_speed:.2f}'])
        if bag and name in mapping.profiles:
            # Playback page: a bag of a real robot (sensor profile) needs the SLAM configuration of that robot
            preset, extra = self.playback.slam_start_args(name, bag)
        if origin not in ('mapping', 'navigation', 'playback'):
            origin = 'monitor'
        is_slam = name in mapping.profiles
        if is_slam:
            # one SLAM at a time: two would share the CPU and the mapping page shows only one
            other = next((n for n in mapping.profiles if n != name and self.procs.get(n)
                          and self.procs.get(n).state() in ('running', 'stopping')), None)
            if other:
                raise ControlError(409, 'stack_running', name=other)
        try:
            verify = partial(self.control.admit, epoch) if epoch is not None else None
            with self.control.manual() if controlled else nullcontext():
                observation = nullcontext()
                if bag and is_slam and slam_configs is not None and slam_configs.has(name):
                    observation = slam_configs.observation(preset, self.maps.measure_sensor(bag))
                with observation:
                    info = self.procs.start(name, extra, preset, origin, before_launch=verify)
                if is_slam:
                    mapping.select(name)
                    mapping.reset()       # 每次开始建图都从空地图开始
                if is_waypoints:
                    self.maps.waypoints.publish(wp_start_speed)
                return info
        except SlamConfigError as e:
            raise ControlError(400, 'slam_config_invalid', reason=str(e))
        except StackClosing as e:
            raise ControlError(409, 'console_restarting', name=e.name)
        except StackRunning as e:
            raise ControlError(409, 'stack_running', name=e.name)
        except OSError as e:          # 命令不存在等
            raise ControlError(500, 'start_failed', name=name, reason=str(e))

    def stop(self, name):
        s = require_stack(self.procs, name)
        if name != self.nav_name:
            return self.procs.request_stop(name)
        with s.instance_lock:
            result = self.procs.request_stop(name)
            try:
                self.navdata.cancel_goal()
            finally:
                self.control.mission.stop()
            return result

    def log(self, name, lines):
        require_stack(self.procs, name)
        return {'name': name, 'text': self.procs.log_tail(name, max(1, min(lines, 2000)))}

    def waypoints_running(self):
        wp = self.procs.get(self.maps.mapping.stacks.get('waypoints'))
        return wp is not None and wp.state() == 'running'

    def nav_batch_other_busy(self, playback_name):
        mapping = self.maps.mapping
        guards = sorted({
            n for n in ('sim_gui', mapping.stacks.get('waypoints'), playback_name, *mapping.profiles)
            if n and self.procs.get(n)
        })
        return [s for s in guards if self.procs.get(s).state() in ('running', 'stopping')]
