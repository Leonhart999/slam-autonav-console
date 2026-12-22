import { useFleetDialog } from './useFleetDialog'
import { useState } from 'react'
import { ArrowUp, ArrowDown, Plus, Trash2, X } from 'lucide-react'
import {
  fleetStepText,
  type FleetPlan,
  type FleetState,
  type FleetStep,
} from '../../../../shared/fleet'
const id = () => crypto.randomUUID()
export default function PlanEditor({
  state,
  initial,
  onSave,
  onClose,
}: {
  state: FleetState
  initial?: FleetPlan
  onSave: (p: FleetPlan) => Promise<void>
  onClose: () => void
}) {
  const [plan, setPlan] = useState<FleetPlan>(() =>
    structuredClone(
      initial ?? {
        id: '',
        name: '新建仓储流程',
        mode: state.mode,
        timeout: 600,
        lanes: [{ id: id(), name: '搬运角色', vehicleId: 'auto', steps: [] }],
      },
    ),
  )
  const [error, setError] = useState(''),
    [saving, setSaving] = useState(false)
  const updateLane = (index: number, patch: Partial<FleetPlan['lanes'][number]>) =>
    setPlan((p) => ({ ...p, lanes: p.lanes.map((l, i) => (i === index ? { ...l, ...patch } : l)) }))
  const updateStep = (li: number, si: number, patch: object) =>
    updateLane(li, {
      steps: plan.lanes[li].steps.map((s, i) => (i === si ? ({ ...s, ...patch } as FleetStep) : s)),
    })
  const addStep = (li: number, kind: FleetStep['kind']) => {
    const extra =
      kind === 'navigate'
        ? { stationId: state.stations[0]?.id ?? '' }
        : kind === 'wait'
          ? { seconds: 3 }
          : ['emit', 'await'].includes(kind)
            ? { signal: '货物就绪' }
            : ['acquire', 'release'].includes(kind)
              ? { resourceId: state.resources[0]?.id ?? '' }
              : {}
    updateLane(li, {
      steps: [
        ...plan.lanes[li].steps,
        { id: id(), name: fleetStepText[kind], kind, ...extra } as FleetStep,
      ],
    })
  }
  const dialog = useFleetDialog(onClose, saving)
  return (
    <div className="dialog-backdrop">
      <section
        {...dialog}
        role="dialog"
        aria-modal="true"
        aria-label="编辑车队流程"
        className="fleet-editor desktop-dialog"
      >
        <header>
          <div>
            <h2>{initial ? '编辑流程' : '新建流程'}</h2>
            <p>
              {plan.lanes.length} 个车辆角色 · {plan.lanes.reduce((n, l) => n + l.steps.length, 0)}{' '}
              个步骤
            </p>
          </div>
          <button
            className="icon-button"
            aria-label="关闭流程编辑"
            disabled={saving}
            onClick={onClose}
          >
            <X size={18} />
          </button>
        </header>
        <form
          onSubmit={(e) => {
            e.preventDefault()
            setSaving(true)
            setError('')
            void onSave(plan)
              .then(onClose)
              .catch((e) => setError(String(e)))
              .finally(() => setSaving(false))
          }}
        >
          <div className="fleet-editor-body">
            <div className="fleet-form-grid">
              <label>
                流程名称
                <input
                  value={plan.name}
                  maxLength={80}
                  onChange={(e) => setPlan({ ...plan, name: e.target.value })}
                  required
                />
              </label>
              <label>
                执行模式
                <input readOnly value={plan.mode === 'simulated' ? '模拟车辆' : '真实车辆'} />
              </label>
              <label>
                超时（秒）
                <input
                  type="number"
                  min="30"
                  max="86400"
                  value={plan.timeout}
                  onChange={(e) => setPlan({ ...plan, timeout: Number(e.target.value) })}
                />
              </label>
            </div>
            <p className="muted-text">
              每个角色分配一台车，角色之间可并行；事件只在同一订单内生效。进入共享区域前申请，退出后释放。
            </p>
            {plan.lanes.map((lane, li) => (
              <section className="fleet-role-editor" key={lane.id}>
                <div className="fleet-role-header">
                  <span className="fleet-role-index">角色 {li + 1}</span>
                  <label>
                    角色名称
                    <input
                      value={lane.name}
                      maxLength={40}
                      onChange={(e) => updateLane(li, { name: e.target.value })}
                    />
                  </label>
                  <label>
                    分配车辆
                    <select
                      value={lane.vehicleId}
                      onChange={(e) => updateLane(li, { vehicleId: e.target.value })}
                    >
                      <option value="auto">自动选择空闲车</option>
                      {state.vehicles
                        .filter((v) => v.mode === plan.mode)
                        .map((v) => (
                          <option key={v.id} value={v.id}>
                            {v.name}
                          </option>
                        ))}
                    </select>
                  </label>
                  <button
                    type="button"
                    className="text-button"
                    disabled={plan.lanes.length === 1}
                    onClick={() =>
                      setPlan({ ...plan, lanes: plan.lanes.filter((_, i) => i !== li) })
                    }
                  >
                    删除角色
                  </button>
                </div>
                {!lane.steps.length && (
                  <p className="empty-line">还没有步骤，从下方选择动作开始编排。</p>
                )}
                <ol className="fleet-step-editor">
                  {lane.steps.map((s, si) => (
                    <li key={s.id}>
                      <span className="fleet-step-number">{si + 1}</span>
                      <span>{fleetStepText[s.kind]}</span>
                      <input
                        aria-label={`角色${li + 1}步骤${si + 1}名称`}
                        value={s.name}
                        maxLength={80}
                        onChange={(e) => updateStep(li, si, { name: e.target.value })}
                      />
                      {s.kind === 'navigate' && (
                        <select
                          aria-label="目标站点"
                          value={s.stationId}
                          onChange={(e) => updateStep(li, si, { stationId: e.target.value })}
                        >
                          {state.stations.map((t) => (
                            <option key={t.id} value={t.id}>
                              {t.name}
                            </option>
                          ))}
                        </select>
                      )}
                      {s.kind === 'wait' && (
                        <label className="fleet-inline-field">
                          <input
                            aria-label="等待秒数"
                            type="number"
                            min="0.1"
                            max="3600"
                            step="0.1"
                            value={s.seconds}
                            onChange={(e) =>
                              updateStep(li, si, { seconds: Number(e.target.value) })
                            }
                          />
                          秒
                        </label>
                      )}
                      {(s.kind === 'emit' || s.kind === 'await') && (
                        <input
                          aria-label="事件名称"
                          value={s.signal}
                          maxLength={60}
                          onChange={(e) => updateStep(li, si, { signal: e.target.value })}
                        />
                      )}
                      {(s.kind === 'acquire' || s.kind === 'release') && (
                        <select
                          aria-label="共享区域"
                          value={s.resourceId}
                          onChange={(e) => updateStep(li, si, { resourceId: e.target.value })}
                        >
                          {state.resources.map((r) => (
                            <option key={r.id} value={r.id}>
                              {r.name}
                            </option>
                          ))}
                        </select>
                      )}
                      <div className="fleet-step-tools">
                        <button
                          type="button"
                          className="icon-button"
                          aria-label="上移步骤"
                          disabled={!si}
                          onClick={() => {
                            const steps = [...lane.steps]
                            ;[steps[si - 1], steps[si]] = [steps[si], steps[si - 1]]
                            updateLane(li, { steps })
                          }}
                        >
                          <ArrowUp size={14} />
                        </button>
                        <button
                          type="button"
                          className="icon-button"
                          aria-label="下移步骤"
                          disabled={si === lane.steps.length - 1}
                          onClick={() => {
                            const steps = [...lane.steps]
                            ;[steps[si + 1], steps[si]] = [steps[si], steps[si + 1]]
                            updateLane(li, { steps })
                          }}
                        >
                          <ArrowDown size={14} />
                        </button>
                        <button
                          type="button"
                          className="icon-button"
                          aria-label="删除步骤"
                          onClick={() =>
                            updateLane(li, { steps: lane.steps.filter((_, i) => i !== si) })
                          }
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </li>
                  ))}
                </ol>
                <label className="fleet-add-step">
                  添加步骤
                  <select
                    aria-label="添加步骤"
                    value=""
                    onChange={(e) => {
                      if (e.target.value) addStep(li, e.target.value as FleetStep['kind'])
                    }}
                  >
                    <option value="">选择动作…</option>
                    {Object.entries(fleetStepText).map(([key, label]) => {
                      let requirement = ''
                      if (key === 'navigate' && !state.stations.length) requirement = '需先添加站点'
                      if ((key === 'acquire' || key === 'release') && !state.resources.length)
                        requirement = '需先在车辆管理中选择共享区域'
                      return (
                        <option key={key} value={key} disabled={!!requirement}>
                          {label}
                          {requirement && `（${requirement}）`}
                        </option>
                      )
                    })}
                  </select>
                </label>
              </section>
            ))}
            <button
              type="button"
              className="secondary-button"
              disabled={plan.lanes.length >= 5}
              onClick={() =>
                setPlan({
                  ...plan,
                  lanes: [
                    ...plan.lanes,
                    {
                      id: id(),
                      name: `角色 ${plan.lanes.length + 1}`,
                      vehicleId: 'auto',
                      steps: [],
                    },
                  ],
                })
              }
            >
              <Plus size={15} />
              添加车辆角色
            </button>
            {error && (
              <p className="inline-message error" role="alert">
                {error}
              </p>
            )}
          </div>
          <footer>
            <button type="button" className="secondary-button" disabled={saving} onClick={onClose}>
              取消
            </button>
            <button type="submit" className="primary-button" disabled={saving}>
              {saving ? '保存中…' : '保存流程'}
            </button>
          </footer>
        </form>
      </section>
    </div>
  )
}
