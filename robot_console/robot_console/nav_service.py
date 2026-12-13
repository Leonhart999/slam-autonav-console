"""导航命令、地图可视化数据和运行状态；进程生命周期仍由 NavigationRuntime 管理。"""
from functools import partial
import math
import os

from .console_control import ControlError, require_stack
from .nav_goals import inside, parse_goals
from .nav_mission import NavMissionEstopError
from .nav_runtime import variant_name
from .process_manager import StackClosing, StackRunning
from .solid_models import asset_path as solid_asset_path


def running_localizer(s):
    cmd = s.run_cmd or s.cmd
    arg = next((a for a in cmd if a.startswith('localizer:=')), None)
    return arg.split(':=', 1)[1] if arg else 'amcl'


class NavigationService:
    def __init__(self, nav_cfg, nav_maps, navdata, *, stacks, control, simulation, goals, runtime,
                 variants_dir, scale_lo):
        self.nav_cfg = nav_cfg
        self.nav_maps = nav_maps
        self.navdata = navdata
        self.stacks = stacks
        self.procs = stacks.procs
        self.nav_name = stacks.nav_name
        self.sim_name = stacks.sim_name
        self.control = control
        self.simulation = simulation
        self.goals = goals
        self.runtime = runtime
        self.variants_dir = variants_dir
        self.default_variant = variant_name(runtime.source)
        self.scale_lo = scale_lo
        self.scale_hi = runtime.scale_hi

    def variants(self):
        found = {}
        try:
            for f in sorted(os.listdir(self.variants_dir)):
                if f.startswith('nav2_params_') and f.endswith('.yaml'):
                    found[variant_name(f)] = os.path.join(self.variants_dir, f)
        except OSError:
            pass
        found.setdefault(variant_name(self.runtime.source), self.runtime.source)
        return found

    def speed_status(self, running):
        bv, bw = self.runtime.speed['base_v'], self.runtime.speed['base_w']
        k = self.runtime.speed['scale']
        return {'scale': k, 'max_v': round(bv * k, 3) if bv else None,
                'max_w': round(min(bw * k, self.runtime.cap_w), 3) if bw else None,
                'range': [self.scale_lo, self.scale_hi],
                'applied': bool(running and bv and self.navdata.speed_limit_listeners() > 0),
                'error': self.runtime.speed['error']}

    def nav_map_name(self, s):
        """Active map name parsed from the actual launch command (also works when started from Monitor)."""
        cmd = s.run_cmd or s.cmd
        arg = next((a for a in cmd if a.startswith('map:=')), None)
        path = arg.split(':=', 1)[1] if arg else self.nav_cfg.get('default_map', '')
        base = os.path.basename(path)
        return os.path.basename(os.path.dirname(path)) if base == 'map.yaml' else os.path.splitext(base)[0]

    def cloud(self, name):
        try:
            data = self.nav_maps.cloud(name)
        except (OSError, ValueError, KeyError, AssertionError) as e:
            raise ControlError(400, 'navigation_map_invalid', name=name, reason=str(e))
        if not data:
            raise ControlError(404, 'navigation_cloud_missing', name=name)
        return data

    def solid(self, name):
        asset = self.nav_maps.assets(name)
        data = self.nav_maps.solids.public(asset['preset']) if self.nav_maps.solids and asset['has_solid'] else None
        if data is None:
            raise ControlError(404, 'navigation_solid_missing', name=name)
        return data

    @staticmethod
    def solid_asset(model, path):
        p = solid_asset_path(model, path)
        if p is None:
            raise ControlError(404, 'navigation_solid_missing', name=model)
        return p

    def start(self, name, variant=None, localizer='amcl'):
        epoch = self.control.admit()
        s = require_stack(self.procs, self.nav_name)
        asset = self.nav_maps.assets(name)
        variant = variant or self.default_variant
        src = self.variants().get(variant)
        if src is None:
            raise ControlError(400, 'navigation_variant_unknown', name=variant)
        localizer = (localizer or 'amcl').strip().lower()
        if localizer not in ('amcl', 'gt'):
            raise ControlError(400, 'navigation_localizer_unknown', name=localizer)
        sim = self.procs.get(self.sim_name)
        if sim is None or sim.state() != 'running':
            raise ControlError(409, 'navigation_needs_sim')
        if asset['preset'] and sim.preset and asset['preset'] != sim.preset:
            raise ControlError(409, 'navigation_scene_mismatch', name=name, map=asset['preset'], sim=sim.preset)
        with self.control.manual(), s.instance_lock:
            self.control.require_manual()
            if s.state() in ('running', 'stopping'):
                raise ControlError(409, 'stack_running', name=s.name)
            args = [f"map:={asset['_yaml']}", f'params_file:={src}', f'localizer:={localizer}']
            if localizer == 'gt':
                origin, _ = self.goals.origin(asset)
                if origin:
                    args += [f'start_x:={origin[0]}', f'start_y:={origin[1]}', f'start_yaw:={origin[2]}']
            try:
                info = self.procs.start(self.nav_name, args, sim.preset, 'navigation',
                                        before_launch=partial(self.control.admit, epoch))
            except StackClosing:
                raise ControlError(409, 'console_restarting')
            except StackRunning:
                raise ControlError(409, 'stack_running', name=s.name)
            except OSError as e:
                raise ControlError(500, 'start_failed', name=s.name, reason=str(e))
            return info

    def stop(self):
        self.control.require_manual()
        return self.stacks.stop(self.nav_name)

    def instance_id(self, s):
        return f'{self.control.boot_id}:{s.generation}'

    def check_target(self, s, expected_map, expected_instance):
        # Legacy clients omit both preconditions and target the run active at dispatch.
        if s.state() != 'running':
            raise ControlError(409, 'navigation_not_running')
        if (expected_map is not None or expected_instance is not None) and (
                expected_map != self.nav_map_name(s) or expected_instance != self.instance_id(s)):
            raise ControlError(409, 'navigation_target_changed')

    def checked_pose(self, s, x, y, yaw):
        """Validate the point against the map of the locked navigation instance."""
        if not all(math.isfinite(v) for v in (x, y, yaw)):
            raise ControlError(400, 'navigation_pose_invalid')
        g = self.nav_maps.assets(self.nav_map_name(s))['grid']
        if not inside(g, x, y):
            raise ControlError(400, 'navigation_pose_outside', x=round(x, 2), y=round(y, 2))
        return x, y, math.atan2(math.sin(yaw), math.cos(yaw))

    def initial_pose(self, x, y, yaw, expected_map, expected_instance):
        s = require_stack(self.procs, self.nav_name)
        with self.control.manual(), s.instance_lock:
            self.check_target(s, expected_map, expected_instance)
            x, y, yaw = self.checked_pose(s, x, y, yaw)
            if running_localizer(s) == 'gt':
                raise ControlError(409, 'navigation_gt_no_initial_pose')
            self.navdata.set_initial_pose(x, y, yaw)
            return {'x': x, 'y': y, 'yaw': yaw}

    def run_mission(self, goals, epoch):
        s = require_stack(self.procs, self.nav_name)
        if self.stacks.waypoints_running():
            raise ControlError(409, 'navigation_waypoints_running')   # both would drive /cmd_vel
        if not self.navdata.action.server_is_ready():
            raise ControlError(409, 'navigation_not_ready')
        name = self.nav_map_name(s)
        asset = self.nav_maps.assets(name)
        origin, source = self.goals.origin(asset)
        variant, params_file = self.runtime.variant()
        sim = self.procs.get(self.sim_name)
        ctx = {'map': name, 'map_yaml': str(asset['_yaml']), 'preset': sim.preset if sim else None,
               'variant': variant, 'localizer': running_localizer(s),
               'params_file': params_file, 'nav_cmd': ' '.join(s.run_cmd or s.cmd),
               'sim_cmd': ' '.join(self.simulation.command() or []), 'origin': origin, 'origin_source': source}
        self.control.require_manual()
        try:
            return self.control.mission.start(goals, ctx, self.speed_scale, epoch=epoch)
        except NavMissionEstopError:
            raise ControlError(409, 'navigation_estop')
        except OSError as e:
            raise ControlError(500, 'navigation_record_failed', reason=str(e))

    def goal(self, x, y, yaw, expected_map, expected_instance):
        epoch = self.control.admit()
        s = require_stack(self.procs, self.nav_name)
        with self.control.manual(), s.instance_lock:
            self.check_target(s, expected_map, expected_instance)
            x, y, yaw = self.checked_pose(s, x, y, yaw)
            return self.run_mission([(x, y, yaw)], epoch)

    def mission(self, body, expected_map, expected_instance):
        epoch = self.control.admit()
        s = require_stack(self.procs, self.nav_name)
        with self.control.manual(), s.instance_lock:
            self.check_target(s, expected_map, expected_instance)
            grid = self.nav_maps.assets(self.nav_map_name(s))['grid']
            return self.run_mission(parse_goals(body, grid), epoch)

    def costmap(self, key):
        if key not in ('global', 'local'):
            raise ControlError(404, 'navigation_costmap_missing', name=key)
        out = self.navdata.costmap_png(key)
        if out is None:
            raise ControlError(404, 'navigation_costmap_missing', name=key)
        return out

    def speed_scale(self):
        return self.runtime.speed['scale']

    def set_speed(self, scale):
        s = require_stack(self.procs, self.nav_name)
        with self.control.manual(), s.instance_lock:
            self.control.require_manual()
            if not (math.isfinite(scale) and self.scale_lo <= scale <= self.scale_hi):
                raise ControlError(400, 'navigation_speed_invalid', lo=self.scale_lo, hi=self.scale_hi)
            if self.runtime.speed['base_v'] is None:
                raise ControlError(409, 'navigation_speed_failed', reason=self.runtime.speed['error'] or '')
            self.runtime.speed['scale'] = round(scale, 2)
            if s.state() == 'running':
                self.navdata.set_speed_limit(self.runtime.speed['base_v'] * self.runtime.speed['scale'])
            return self.speed_status(s.state() == 'running')

    def cancel(self):
        self.control.require_manual()
        # Cancelling stops a waypoint mission too (it does not move on to the next goal)
        if not self.control.mission.cancel() and not self.navdata.cancel_goal():
            raise ControlError(409, 'navigation_no_goal')
        return self.navdata.goal_status()

    def status(self):
        s = require_stack(self.procs, self.nav_name)
        with s.instance_lock:
            return self.nav_snapshot(s)

    def nav_snapshot(self, s):
        state = s.state()
        active = state in ('running', 'stopping')
        if state == 'running':
            data = {**self.navdata.snapshot(), **self.navdata.goal_status(), 'costmaps': self.navdata.costmap_versions()}
        else:
            data = {'pose': None, 'scan': [], 'global_path': [], 'local_path': [], 'tf_ok': False,
                    'age': None, 'ready': False, 'error': None, 'goal': None, 'amcl': None,
                    'costmaps': {'global': None, 'local': None}}
        data['speed'] = self.speed_status(state == 'running')
        data['mission'] = self.control.mission.status()
        data['variant'] = self.runtime.variant()[0] if active else None
        data['localizer'] = running_localizer(s) if active else None
        return {'type': 'navigation', 'state': state, 'map': self.nav_map_name(s) if active else None,
                'instance': self.instance_id(s) if active else None,
                **self.simulation.snapshot(),
                'exit_code': s.exit_code if state == 'exited' else None, **data}
