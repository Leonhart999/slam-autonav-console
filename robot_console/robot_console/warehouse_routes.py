"""仓储移动机器人仿真 HTTP 接口（/api/warehouse/*）。"""
from fastapi import Body, HTTPException
from fastapi.responses import FileResponse

from .warehouse_ros import WarehouseRosError
from .warehouse_service import WarehouseError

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
    except (WarehouseError, WarehouseRosError) as exc:
        raise HTTPException(exc.status, detail={'code': exc.code, 'params': exc.params}) from exc


def register_warehouse_routes(app, warehouse):
    # ---------------- 仿真状态与控制 ----------------

    @app.get('/api/warehouse/status')
    def warehouse_status():
        return warehouse.snapshot()

    @app.get('/api/warehouse/map')
    def warehouse_map():
        return call(warehouse.map_snapshot)

    @app.post('/api/warehouse/start')
    def warehouse_start(body: dict | None = Body(default=None)):
        return call(warehouse.start_simulation, body or {})

    @app.post('/api/warehouse/stop')
    def warehouse_stop():
        return call(warehouse.stop_simulation)

    @app.post('/api/warehouse/reset/simulation')
    def warehouse_reset_simulation():
        return call(warehouse.reset_simulation)

    @app.post('/api/warehouse/reset/safety')
    def warehouse_reset_safety():
        return call(warehouse.reset_safety)

    @app.post('/api/warehouse/reset/localization')
    def warehouse_reset_localization():
        return call(warehouse.reset_localization)

    @app.post('/api/warehouse/scenario/switch')
    def warehouse_switch_scenario(body: dict | None = Body(default=None)):
        return call(warehouse.set_shift_scenario, body or {})

    @app.post('/api/warehouse/dynamic-obstacle')
    def warehouse_dynamic_obstacle(body: dict | None = Body(default=None)):
        return call(warehouse.set_dynamic_obstacle, body or {})

    # ---------------- 搬运任务 ----------------

    @app.post('/api/warehouse/mission/start')
    def warehouse_mission_start(body: dict | None = Body(default=None)):
        return call(warehouse.start_mission, body or {})

    @app.post('/api/warehouse/mission/control')
    def warehouse_mission_control(body: dict | None = Body(default=None)):
        return call(warehouse.control_mission, (body or {}).get('command'))

    @app.post('/api/warehouse/mission/cancel')
    def warehouse_mission_cancel():
        return call(warehouse.cancel_mission)

    # ---------------- 故障注入（业务 + 通信传输 + 安全 + 定时窗口） ----------------

    @app.post('/api/warehouse/faults/apply')
    def warehouse_fault_apply(body: dict | None = Body(default=None)):
        return call(warehouse.apply_fault, body or {})

    @app.post('/api/warehouse/faults/clear')
    def warehouse_fault_clear():
        return call(warehouse.clear_fault)

    @app.post('/api/warehouse/faults/transport/apply')
    def warehouse_transport_apply(body: dict | None = Body(default=None)):
        return call(warehouse.apply_transport_fault, body or {})

    @app.post('/api/warehouse/faults/transport/clear')
    def warehouse_transport_clear():
        return call(warehouse.clear_transport_fault)

    @app.post('/api/warehouse/faults/safety')
    def warehouse_fault_safety(body: dict | None = Body(default=None)):
        return call(warehouse.set_safety_input, body or {})

    @app.post('/api/warehouse/faults/window')
    def warehouse_fault_window(body: dict | None = Body(default=None)):
        body = body or {}
        return call(warehouse.window.start, body.get('preset'), body.get('duration'))

    @app.post('/api/warehouse/faults/window/cancel')
    def warehouse_fault_window_cancel():
        return call(warehouse.window.cancel)

    # ---------------- 场景库与自动化测试任务 ----------------

    @app.get('/api/warehouse/scenarios')
    def warehouse_scenarios():
        return {
            'scenarios': warehouse.list_scenarios(),
            'scenarios_dir': str(warehouse.scenarios_dir),
        }

    @app.post('/api/warehouse/scenarios/run')
    def warehouse_scenario_run(body: dict | None = Body(default=None)):
        body = body or {}
        return call(warehouse.start_scenario_job, body.get('scenario_id'), 'scenario')

    @app.post('/api/warehouse/abnormal/run')
    def warehouse_abnormal_run(body: dict | None = Body(default=None)):
        return call(warehouse.start_abnormal, body or {})

    @app.post('/api/warehouse/reliability/run')
    def warehouse_reliability_run(body: dict | None = Body(default=None)):
        return call(warehouse.start_reliability, body or {})

    @app.post('/api/warehouse/stress/run')
    def warehouse_stress_run(body: dict | None = Body(default=None)):
        return call(warehouse.start_stress, body or {})

    @app.post('/api/warehouse/performance/run')
    def warehouse_performance_run(body: dict | None = Body(default=None)):
        return call(warehouse.start_performance, body or {})

    @app.get('/api/warehouse/jobs')
    def warehouse_jobs():
        return warehouse.list_jobs()

    @app.get('/api/warehouse/jobs/{job_id}')
    def warehouse_job_get(job_id: str):
        return call(warehouse.get_job, job_id)

    @app.post('/api/warehouse/jobs/{job_id}/cancel')
    def warehouse_job_cancel(job_id: str):
        return call(warehouse.cancel_job, job_id)

    @app.delete('/api/warehouse/jobs/{job_id}')
    def warehouse_job_delete(job_id: str):
        return call(warehouse.delete_job, job_id)

    @app.get('/api/warehouse/evidence')
    def warehouse_evidence(path: str):
        resolved = call(warehouse.evidence_path, path)
        media = MEDIA_TYPES.get(resolved.suffix.lower(), 'application/octet-stream')
        return FileResponse(resolved, media_type=media, filename=resolved.name)
