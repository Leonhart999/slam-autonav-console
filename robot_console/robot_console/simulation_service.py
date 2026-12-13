"""从导航地图启动仿真，并按实例代次异步停止或重启。"""
from functools import partial
import threading

from .console_control import ControlError, require_stack
from .process_manager import StackClosing, StackRunning


class SimulationService:
    # ---- Simulation switch of the navigation page. There is only one Gazebo, shared with the mapping page;
    # starting it here uses the scene recorded in the map, so the robot spawns where the map origin is
    # (AMCL's default initial pose). A simulation started elsewhere may have a robot that already moved.
    def __init__(self, procs, control, maps, playback, nav_name, nav_maps, *, format_error=repr):
        self.procs = procs
        self.control = control
        self.maps = maps
        self.playback = playback
        self.sim_name = maps.sim_name
        self.presets = maps.presets
        self.nav_name = nav_name
        self.nav_maps = nav_maps
        self.format_error = format_error
        self.job = {'state': 'idle', 'error': None}     # idle / stopping / restarting
        self.thread = None
        self._lock = threading.Lock()

    def _preset(self, name):
        preset = self.nav_maps.assets(name)['preset']
        if not preset or preset not in self.presets:
            raise ControlError(409, 'navigation_sim_no_scene', name=name)
        return preset

    def _start(self, preset, epoch):
        _, extra = self.maps.preset_args(self.sim_name, preset)
        return self.procs.start(self.sim_name, extra, preset, 'navigation',
                                before_launch=partial(self.control.admit, epoch))

    def _run_job(self, kind, preset, epoch, generations):
        failure = None
        try:
            with self.control.manual():
                for name, generation in generations:
                    self.control.admit(epoch)
                    self.procs.stop(name, expected_generation=generation)
                if kind == 'restarting':
                    self.control.admit(epoch)
                    self._start(preset, epoch)
        except Exception as exc:
            failure = self.format_error(exc)
        finally:
            with self._lock:
                self.job.update(state='idle', error=failure)

    def _launch_job(self, kind, preset=None, *, epoch):
        with self._lock:
            self.control.admit(epoch)
            if self.job['state'] != 'idle':
                raise ControlError(409, 'navigation_sim_busy')
            generations = [(n, require_stack(self.procs, n).generation) for n in (self.nav_name, self.sim_name)]
            t = threading.Thread(target=self._run_job, args=(kind, preset, epoch, generations), daemon=True)
            self.job.update(state=kind, error=None)
            self.thread = t
            try:
                t.start()
            except RuntimeError:
                self.job.update(state='idle')
                raise
            return dict(self.job)

    def start(self, name):
        epoch = self.control.admit()
        if self.playback.player_active():
            raise ControlError(409, 'playback_running', name=self.playback.stack)
        preset = self._preset(name)
        try:
            with self._lock, self.control.manual():
                if self.job['state'] != 'idle':
                    raise ControlError(409, 'navigation_sim_busy')
                return self._start(preset, epoch)
        except StackClosing:
            raise ControlError(409, 'console_restarting')
        except StackRunning as e:
            if e.name == self.playback.stack:
                raise ControlError(409, 'playback_running', name=e.name)
            raise ControlError(409, 'stack_running', name=e.name)
        except OSError as e:
            raise ControlError(500, 'start_failed', name=self.sim_name, reason=str(e))

    def stop(self):
        self.control.require_manual()
        return self._launch_job('stopping', epoch=self.control.admit())

    def restart(self, name):
        epoch = self.control.admit()
        if self.playback.player_active():
            raise ControlError(409, 'playback_running', name=self.playback.stack)
        return self._launch_job('restarting', self._preset(name), epoch=epoch)

    def command(self):
        sim = self.procs.get(self.sim_name)
        return (sim.run_cmd or sim.cmd) if sim is not None else None

    def world_cmd_for_preset(self, preset):
        """Simulation arguments of a scene preset (only world:= matters), for maps saved while no sim runs."""
        args = ((self.presets.get(preset) or {}).get('args') or {}).get('sim') if preset else None
        return list(args) if isinstance(args, list) else self.command()

    def snapshot(self):
        sim = self.procs.get(self.sim_name)
        return {'sim_running': sim is not None and sim.state() == 'running',
                'sim_preset': sim.preset if sim is not None else None,
                'sim': {'state': sim.state() if sim else 'idle', 'origin': sim.origin if sim else None,
                        'job': self.job['state'], 'error': self.job['error']}}
