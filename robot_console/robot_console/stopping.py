"""各个停止入口共用相同的停止顺序，不依赖 HTTP 或文件归档。"""
import logging


LOG = logging.getLogger(__name__)


class StopCoordinator:
    def __init__(self, mission, teleop, navdata, node, procs, batches):
        self.mission = mission
        self.teleop = teleop
        self.navdata = navdata
        self.node = node
        self.procs = procs
        self.batches = batches

    def stop(self, reason, *, closing=False, interrupt_tasks=None, cancel_plugins=None):
        failures = []

        def attempt(action, *args):
            try:
                return action(*args)
            except Exception as exc:
                failures.append(exc)
                LOG.exception('Stop step failed: %s', action)

        with self.batches.stopping(reason, closing=closing):
            ticket = attempt(self.mission.request_estop)
            try:
                # 任何一步失败，都要继续尝试其他停车手段。不要在此之前读进程状态或等待磁盘。
                attempt(self.teleop.lock)
                attempt(self.navdata.cancel_goal)
                cancelled = attempt(self.node.estop)
                if closing:
                    attempt(self.procs.close)
                if closing or reason == 'interrupt':
                    stopped = [s['name'] for s in attempt(self.procs.status) or ()
                               if s['state'] in ('running', 'stopping')]
                else:
                    stopped = attempt(self.procs.estop_names) or []
                if not closing:
                    for name in stopped:
                        attempt(self.procs.request_stop, name)
                result = {'cancelled_actions': cancelled, 'stopped_stacks': stopped}
                if reason == 'interrupt':
                    result['interrupted_tasks'] = attempt(interrupt_tasks) if interrupt_tasks else []
                    result['cancelled_plugin_jobs'] = attempt(cancel_plugins) if cancel_plugins else []
            finally:
                if ticket is not None:
                    try:
                        self.mission.finish_estop(ticket)
                    except OSError:
                        # 紧急停止与保存记录是两个结果。不要把已完成的停车报告成未执行。
                        LOG.exception('Could not finalize the stopped navigation run')
                    except Exception as exc:
                        failures.append(exc)
                        LOG.exception('Could not finish the navigation stop')
        if failures:
            raise failures[0]
        return result
