"""Route orchestration. Navigation supplies goal transport, guards and map checks.

Executed on the same executor as Navigation: there is only one task owner.
"""
import math
import time


class RouteExecution:
    def update_route_clock(self, now):
        delta = max(0., now-self.route_clock_at)
        if self.task['status'] in ('paused', 'route_blocked'):
            self.deadline += delta
            self.station_deadline += delta
            self.station_started += delta
            self.task['pausedSeconds'] += delta
        self.route_clock_at = now


    def record_station(self, outcome, message):
        self.task['stationResults'].append(dict(
            cycle=self.route_cycle + 1, index=self.route_index + 1,
            name=self.route_goals[self.route_index]['name'], outcome=outcome,
            elapsed=round(max(0., time.monotonic()-self.station_started), 1),
            endedAt=time.time()*1000, message=message))
        self.task['stationResults'] = self.task['stationResults'][-2000:]


    def block_route(self, message):
        self.cancel_photo()
        self.update_route_clock(time.monotonic())
        self.disable()
        self.record_station('failed', message)
        self.goal_handle = self.result_future = self.goal_future = self.cancel_future = None
        self.cancel_sent = self.route_pause_pending = False
        self.route_in_dwell = False
        self.plan = []
        self.task.update(status='route_blocked', message=message, distance=None)
        self.log_history()


    def route_action(self, action):
        if action not in ('retry', 'skip') or not self.task_active or self.task['status'] != 'route_blocked':
            raise ValueError('当前没有待处理的巡航站点')
        self.queue_route_check('route_' + action)


    def check_route_resume(self):
        error = self.ready_error()
        if error: raise ValueError(error)
        if self.guard_enabled or self.active_goals:
            raise ValueError('正在等待导航停止与速度锁定确认，请稍后重试')


    def queue_route_check(self, action):
        if self.job: raise ValueError('正在核对路线，请稍后操作')
        self.check_route_resume()
        self.task.update(routeChecking=True, message='正在核对地图与停车点版本')
        self.job = (action, self.worker.submit(self.check_route_version, self.path,
                                              self.revision, self.route_revision))


    def complete_route_check(self, action):
        # The IO check may take time. Recheck live sensors and the stop
        # acknowledgement on the executor before re-enabling velocity.
        self.task['routeChecking'] = False
        self.check_route_resume()
        self.update_route_clock(time.monotonic())
        if action == 'route_skip':
            self.record_station('skipped', '用户跳过本站')
            self.advance_route()
        elif action == 'route_retry':
            self.station_deadline = time.monotonic()+self.task['timeout']
            self.station_started = time.monotonic()
            self.enable_route()
        else:
            self.route_pause_pending = False
            if self.route_in_dwell:
                self.route_dwell_until = time.monotonic()+self.route_dwell_remaining
                self.task.update(status='dwell', message='巡航已继续，完成剩余停留后前往下一站')
            else:
                self.enable_route()
            self.log_history()




    def advance_route(self):
        self.route_in_dwell = False
        self.route_index += 1
        if self.route_index >= len(self.route_goals):
            self.route_cycle += 1
            self.route_index = 0
        if self.route_cycle >= self.route_repeat:
            self.finish('succeeded', '巡航已结束（含跳过站点）' if any(
                r['outcome'] == 'skipped' for r in self.task['stationResults']) else '巡航路线已完成')
            return
        self.station_deadline = time.monotonic()+self.task['timeout']
        self.station_started = time.monotonic()
        self.task.update(waypointIndex=self.route_index+1, routeCycle=self.route_cycle+1, dwellRemaining=0.)
        self.enable_route()


    def route_arrived(self, now):
        self.cancel_photo()
        self.photo_wait_started = now
        self.photo_stopped_at = None
        self.poll_view(now)
        pose, target = self.pose, self.task.get('target')
        self.task['distance'] = (math.hypot(pose['x']-target['x'], pose['y']-target['y'])
                                 if pose and target else None)
        self.record_station('succeeded', '已到达停车点')
        self.disable()
        self.goal_handle = self.result_future = self.cancel_future = None
        self.cancel_sent = False
        self.route_in_dwell = True
        self.route_dwell_remaining = self.route_goals[self.route_index]['dwell']
        self.route_dwell_until = now+self.route_dwell_remaining
        self.task.update(status='paused' if self.route_pause_pending else 'dwell',
                         dwellRemaining=self.route_dwell_remaining,
                         message=f"已到达 {self.route_goals[self.route_index]['name']}，停留 {self.route_dwell_remaining:g} 秒")
        self.route_pause_pending = False
        self.plan = []
        self.log_history()


    def pause_route(self):
        if not self.route_goals or not self.task_active:
            raise ValueError('当前没有可暂停的巡航任务')
        if self.task['status'] not in ('enabling', 'sending', 'running', 'dwell', 'paused', 'pausing'):
            raise ValueError('当前阶段无法暂停巡航')
        if self.task['status'] in ('paused', 'pausing'): return
        self.update_route_clock(time.monotonic())
        if self.task['status'] == 'dwell':
            self.route_dwell_remaining = max(0.0, self.route_dwell_until-time.monotonic())
            self.task.update(status='paused', message='巡航已暂停；继续后完成剩余停留')
            self.disable()
            self.log_history()
            return
        self.route_pause_pending = True
        self.task.update(status='pausing', message='正在请求 Nav2 停止当前目标并暂停巡航')
        if self.goal_handle and not self.cancel_sent:
            self.cancel_sent = True
            self.cancel_future = self.goal_handle.cancel_goal_async()
        self.disable()
        self.log_history()


    def resume_route(self):
        if not self.route_goals or not self.task_active or self.task['status'] != 'paused':
            raise ValueError('当前没有已暂停的巡航任务')
        self.queue_route_check('route_resume')


    def cancel_photo(self):
        job = getattr(self, 'photo_job', None)
        if job:
            job[1].set()
        self.photo_job = None

    def complete_station_photo(self, now):
        """Called only after dwell, fresh sensors and disabled navigation output."""
        station = self.route_goals[self.route_index]
        if not station.get('capture'):
            return True
        job = getattr(self, 'photo_job', None)
        if job:
            if not job[0].done():
                return False
            self.photo_job = None
            try:
                photo = job[0].result()
                self.task['stationResults'][-1].update(photo=photo, message='已到达并保存照片')
                self.log_history()
                return True
            except Exception as exc:
                self.block_route(f'到点拍照失败：{exc}；可重试、跳过或结束巡航')
                return False
        pose = self.node.pose
        stopped = pose and abs(pose['linear']) < .01 and abs(pose['angular']) < .03
        if not stopped:
            self.photo_stopped_at = None
        elif getattr(self, 'photo_stopped_at', None) is None:
            self.photo_stopped_at = now
        if not stopped or now-self.photo_stopped_at < .5:
            self.task['message'] = '正在等待底盘停稳后拍照'
            if now-max(self.photo_wait_started, self.route_dwell_until) > 10:
                self.block_route('未确认底盘停稳，未拍照；请检查底盘状态')
            return False
        config = self.node.config
        ip = self.node.address_discovery.get('cameraIp') or config.get('cameraIp')
        if not ip:
            self.block_route('尚未发现摄像头，无法完成到点拍照')
            return False
        self.photo_job = self.node.inspection.submit(ip, dict(self.task, capturePose=self.pose), station, self.route_cycle+1, self.route_index+1)
        self.task['message'] = '已停稳，正在获取新的摄像头图像'
        return False
