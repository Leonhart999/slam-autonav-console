"""割草仿真 HTTP 接口（/api/mower/*）。

业务逻辑在 mower_service.py / mower_ros.py；这里只做路由注册、错误码转换和证据文件下载。
所有接口返回 JSON（NaN/Infinity 已在服务层转换为 null）。
"""
from fastapi import Body, HTTPException
from fastapi.responses import FileResponse

from .mower_ros import MowerRosError
from .mower_service import MowerError

MEDIA_TYPES = {'.json': 'application/json', '.md': 'text/markdown; charset=utf-8',
               '.xml': 'application/xml', '.yaml': 'text/yaml; charset=utf-8',
               '.yml': 'text/yaml; charset=utf-8', '.log': 'text/plain; charset=utf-8',
               '.txt': 'text/plain; charset=utf-8'}


def call(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except (MowerError, MowerRosError) as exc:
        raise HTTPException(exc.status, detail={'code': exc.code, 'params': exc.params}) from exc


def register_mower_routes(app, mower):
    # ---------------- 仿真状态与控制 ----------------

    @app.get('/api/mower/status')
    def mower_status():
        return mower.snapshot()

    @app.get('/api/mower/map')
    def mower_map():
        return call(mower.map_snapshot)

    @app.post('/api/mower/start')
    def mower_start(body: dict | None = Body(default=None)):
        return call(mower.start_simulation, body or {})

    @app.post('/api/mower/stop')
    def mower_stop():
        return call(mower.stop_simulation)

    @app.post('/api/mower/reset/simulation')
    def mower_reset_simulation():
        return call(mower.reset_simulation)

    @app.post('/api/mower/reset/safety')
    def mower_reset_safety():
        return call(mower.reset_safety)

    @app.post('/api/mower/battery')
    def mower_battery(body: dict | None = Body(default=None)):
        return call(mower.set_battery, body or {})

    # ---------------- 任务 ----------------

    @app.post('/api/mower/plan')
    def mower_plan(body: dict | None = Body(default=None)):
        return call(mower.plan_coverage, body or {})

    @app.post('/api/mower/mission/start')
    def mower_mission_start(body: dict | None = Body(default=None)):
        return call(mower.start_mission, body or {})

    @app.post('/api/mower/mission/control')
    def mower_mission_control(body: dict | None = Body(default=None)):
        return call(mower.control_mission, (body or {}).get('command'))

    @app.post('/api/mower/mission/cancel')
    def mower_mission_cancel():
        return call(mower.cancel_mission)

    # ---------------- 故障注入 ----------------

    @app.post('/api/mower/faults/sensor')
    def mower_fault_sensor(body: dict | None = Body(default=None)):
        return call(mower.set_sensor, body or {})

    @app.post('/api/mower/faults/safety')
    def mower_fault_safety(body: dict | None = Body(default=None)):
        return call(mower.set_safety, body or {})

    @app.post('/api/mower/faults/localization')
    def mower_fault_localization(body: dict | None = Body(default=None)):
        return call(mower.set_localization_fault, body or {})

    @app.post('/api/mower/faults/perception')
    def mower_fault_perception(body: dict | None = Body(default=None)):
        return call(mower.set_perception_fault, body or {})

    @app.post('/api/mower/faults/window')
    def mower_fault_window(body: dict | None = Body(default=None)):
        body = body or {}
        return call(mower.window.start, body.get('preset'), body.get('duration'))

    @app.post('/api/mower/faults/window/cancel')
    def mower_fault_window_cancel():
        return call(mower.window.cancel)

    @app.post('/api/mower/obstacles/manage')
    def mower_obstacles_manage(body: dict | None = Body(default=None)):
        return call(mower.obstacle_manage, body or {})

    @app.post('/api/mower/obstacles/reset')
    def mower_obstacles_reset():
        return call(mower.obstacle_reset)

    @app.post('/api/mower/voice')
    def mower_voice(body: dict | None = Body(default=None)):
        return call(mower.voice, body or {})

    # ---------------- 场景与测试任务 ----------------

    @app.get('/api/mower/scenarios')
    def mower_scenarios():
        return {'scenarios': mower.list_scenarios(),
                'fault_types': list(mower.cfg.get('fault_types') or []),
                'scenarios_dir': str(mower.scenarios_dir)}

    @app.post('/api/mower/scenarios/run')
    def mower_scenario_run(body: dict | None = Body(default=None)):
        body = body or {}
        return call(mower.start_scenario_job, body.get('scenario_id'), 'scenario')

    @app.post('/api/mower/abnormal/run')
    def mower_abnormal_run(body: dict | None = Body(default=None)):
        return call(mower.start_abnormal, body or {})

    @app.post('/api/mower/reliability/run')
    def mower_reliability_run(body: dict | None = Body(default=None)):
        return call(mower.start_reliability, body or {})

    @app.post('/api/mower/stress/run')
    def mower_stress_run(body: dict | None = Body(default=None)):
        return call(mower.start_stress, body or {})

    @app.post('/api/mower/performance/run')
    def mower_performance_run(body: dict | None = Body(default=None)):
        return call(mower.start_performance, body or {})

    @app.get('/api/mower/jobs')
    def mower_jobs():
        return mower.list_jobs()

    @app.get('/api/mower/jobs/{job_id}')
    def mower_job_get(job_id: str):
        return call(mower.get_job, job_id)

    @app.post('/api/mower/jobs/{job_id}/cancel')
    def mower_job_cancel(job_id: str):
        return call(mower.cancel_job, job_id)

    @app.delete('/api/mower/jobs/{job_id}')
    def mower_job_delete(job_id: str):
        return call(mower.delete_job, job_id)

    @app.get('/api/mower/evidence')
    def mower_evidence(path: str):
        resolved = call(mower.evidence_path, path)
        media = MEDIA_TYPES.get(resolved.suffix.lower(), 'application/octet-stream')
        return FileResponse(resolved, media_type=media, filename=resolved.name)
