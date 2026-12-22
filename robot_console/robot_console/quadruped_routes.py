"""四足机器狗仿真 HTTP 接口（/api/quadruped/*）。"""
from fastapi import Body, HTTPException
from fastapi.responses import FileResponse

from .quadruped_ros import QuadrupedRosError
from .quadruped_service import QuadrupedError

MEDIA_TYPES = {
    '.json': 'application/json',
    '.md': 'text/markdown; charset=utf-8',
    '.xml': 'application/xml',
    '.yaml': 'text/yaml; charset=utf-8',
    '.yml': 'text/yaml; charset=utf-8',
    '.log': 'text/plain; charset=utf-8',
    '.txt': 'text/plain; charset=utf-8',
}


def call(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except (QuadrupedError, QuadrupedRosError) as exc:
        raise HTTPException(exc.status, detail={'code': exc.code, 'params': exc.params}) from exc


def register_quadruped_routes(app, quadruped):
    # ---------------- 仿真状态、模型与控制 ----------------

    @app.get('/api/quadruped/status')
    def quadruped_status():
        return quadruped.snapshot()

    @app.get('/api/quadruped/map')
    def quadruped_map():
        return call(quadruped.map_snapshot)

    @app.post('/api/quadruped/start')
    def quadruped_start(body: dict | None = Body(default=None)):
        return call(quadruped.start_simulation, body or {})

    @app.post('/api/quadruped/stop')
    def quadruped_stop():
        return call(quadruped.stop_simulation)

    @app.post('/api/quadruped/model')
    def quadruped_model(body: dict | None = Body(default=None)):
        return call(quadruped.set_model, (body or {}).get('model'))

    @app.post('/api/quadruped/state')
    def quadruped_set_state(body: dict | None = Body(default=None)):
        return call(quadruped.set_state, body or {})

    @app.post('/api/quadruped/recover')
    def quadruped_recover():
        return call(quadruped.recover)

    @app.post('/api/quadruped/estop')
    def quadruped_estop():
        return call(quadruped.emergency_stop)

    @app.post('/api/quadruped/terrain')
    def quadruped_terrain(body: dict | None = Body(default=None)):
        return call(quadruped.set_terrain, body or {})

    @app.post('/api/quadruped/endurance/preset')
    def quadruped_endurance_preset(body: dict | None = Body(default=None)):
        return call(quadruped.apply_endurance_preset, body or {})

    @app.post('/api/quadruped/endurance/reset')
    def quadruped_endurance_reset():
        return call(quadruped.reset_endurance)

    # ---------------- 巡检/续航自动化任务 ----------------

    @app.post('/api/quadruped/mission/start')
    def quadruped_mission_start(body: dict | None = Body(default=None)):
        return call(quadruped.start_mission, body or {})

    @app.post('/api/quadruped/mission/control')
    def quadruped_mission_control(body: dict | None = Body(default=None)):
        return call(quadruped.control_mission, (body or {}).get('command'))

    @app.post('/api/quadruped/mission/cancel')
    def quadruped_mission_cancel():
        return call(quadruped.cancel_mission)

    # ---------------- 故障注入与定时窗口 ----------------

    @app.post('/api/quadruped/faults/inject')
    def quadruped_fault_inject(body: dict | None = Body(default=None)):
        return call(quadruped.inject_fault, body or {})

    @app.post('/api/quadruped/faults/clear')
    def quadruped_fault_clear(body: dict | None = Body(default=None)):
        auto_recover = bool((body or {}).get('auto_recover', False))
        return call(quadruped.clear_fault, auto_recover)

    @app.post('/api/quadruped/faults/window')
    def quadruped_fault_window(body: dict | None = Body(default=None)):
        body = body or {}
        return call(quadruped.window.start, body.get('preset'), body.get('duration'))

    @app.post('/api/quadruped/faults/window/cancel')
    def quadruped_fault_window_cancel():
        return call(quadruped.window.cancel)

    # ---------------- 场景库与自动化测试 ----------------

    @app.get('/api/quadruped/scenarios')
    def quadruped_scenarios():
        return {
            'scenarios': quadruped.list_scenarios(),
            'scenarios_dir': str(quadruped.scenarios_dir),
        }

    @app.post('/api/quadruped/scenarios/run')
    def quadruped_scenario_run(body: dict | None = Body(default=None)):
        body = body or {}
        return call(quadruped.start_scenario_job, body.get('scenario_ids') or body.get('scenario_id'), body.get('kind_filter'))

    @app.post('/api/quadruped/abnormal/run')
    def quadruped_abnormal_run(body: dict | None = Body(default=None)):
        return call(quadruped.start_abnormal, body or {})

    @app.post('/api/quadruped/reliability/run')
    def quadruped_reliability_run(body: dict | None = Body(default=None)):
        return call(quadruped.start_reliability, body or {})

    @app.post('/api/quadruped/stress/run')
    def quadruped_stress_run(body: dict | None = Body(default=None)):
        return call(quadruped.start_stress, body or {})

    @app.post('/api/quadruped/performance/run')
    def quadruped_performance_run(body: dict | None = Body(default=None)):
        return call(quadruped.start_performance, body or {})

    @app.get('/api/quadruped/jobs')
    def quadruped_jobs():
        return quadruped.list_jobs()

    @app.get('/api/quadruped/jobs/{job_id}')
    def quadruped_job_get(job_id: str):
        return call(quadruped.get_job, job_id)

    @app.post('/api/quadruped/jobs/{job_id}/cancel')
    def quadruped_job_cancel(job_id: str):
        return call(quadruped.cancel_job, job_id)

    @app.delete('/api/quadruped/jobs/{job_id}')
    def quadruped_job_delete(job_id: str):
        return call(quadruped.delete_job, job_id)

    @app.get('/api/quadruped/evidence')
    def quadruped_evidence(path: str):
        resolved = call(quadruped.evidence_path, path)
        media = MEDIA_TYPES.get(resolved.suffix.lower(), 'application/octet-stream')
        return FileResponse(resolved, media_type=media, filename=resolved.name)
