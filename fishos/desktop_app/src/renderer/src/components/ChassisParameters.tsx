import { useState } from 'react'
import type { RobotState } from '../../../shared/robot'
import type { ChassisParameterKey } from '../../../shared/desktop-api'

const fields: {
  key: ChassisParameterKey
  label: string
  min: number
  max: number
  step: number
  unit: string
  restart: boolean
}[] = [
  { key: 'pid_kp', label: 'PID Kp', min: 0, max: 5, step: 0.001, unit: '—', restart: false },
  { key: 'pid_ki', label: 'PID Ki', min: 0, max: 5, step: 0.001, unit: '—', restart: false },
  { key: 'pid_kd', label: 'PID Kd', min: 0, max: 5, step: 0.001, unit: '—', restart: false },
  {
    key: 'pid_outlimit',
    label: 'PID 输出上限',
    min: 1,
    max: 100,
    step: 1,
    unit: '%',
    restart: false,
  },
  {
    key: 'wheel_distance',
    label: '轮距',
    min: 120,
    max: 250,
    step: 0.1,
    unit: 'mm',
    restart: true,
  },
  { key: 'wheel_diameter', label: '轮径', min: 40, max: 100, step: 1, unit: 'mm', restart: true },
  {
    key: 'reducate_ration',
    label: '减速比',
    min: 1,
    max: 100,
    step: 0.1,
    unit: '—',
    restart: true,
  },
  {
    key: 'pulse_ration',
    label: '编码器脉冲比',
    min: 1,
    max: 2048,
    step: 1,
    unit: 'pulse/rev',
    restart: true,
  },
]

export default function ChassisParameters({ robot }: { robot: RobotState }) {
  const [values, setValues] = useState<Partial<Record<ChassisParameterKey, string>>>({})
  const [drafts, setDrafts] = useState<Partial<Record<ChassisParameterKey, string>>>({})
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const readAll = async () => {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const results = await Promise.all(
        fields.map((field) => window.desktop.readChassisParameter(field.key)),
      )
      const next = Object.fromEntries(
        results.map((result) => {
          if (!result.success) throw new Error(result.message || `读取 ${result.key} 失败`)
          return [result.key, result.value]
        }),
      ) as Record<ChassisParameterKey, string>
      setValues(next)
      setDrafts(next)
      setNotice('参数已从底盘回读。')
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  const write = async (key: ChassisParameterKey) => {
    const field = fields.find((item) => item.key === key)!
    const raw = drafts[key]
    const value = Number(raw)
    if (
      raw === undefined ||
      !Number.isFinite(value) ||
      value < field.min ||
      value > field.max ||
      (key === 'wheel_diameter' && !Number.isInteger(value))
    ) {
      setError(`${field.label} 的范围是 ${field.min}～${field.max} ${field.unit}`)
      return
    }
    if (!window.confirm(`确认写入 ${field.label} = ${value} ${field.unit}？请确保小车静止。`))
      return
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const result = await window.desktop.writeChassisParameter(key, value)
      if (!result.success) throw new Error(result.message || '底盘拒绝了参数写入')
      setValues((current) => ({ ...current, [key]: result.value }))
      setDrafts((current) => ({ ...current, [key]: result.value }))
      setNotice(
        `${field.label}：${result.message}${result.restartRequired ? ' 请停车后手动重启底盘。' : ''}`,
      )
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="settings-section chassis-parameters">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3>底盘参数管理</h3>
          <p>先从底盘读取，再修改单项参数。写入要求已连接、里程计有效且小车静止。</p>
        </div>
        <button
          className="secondary-button"
          disabled={busy || !robot.connected}
          onClick={() => void readAll()}
        >
          {busy ? '处理中…' : '从底盘读取'}
        </button>
      </div>
      {!robot.connected && (
        <p className="muted-text">请先连接小车；参数操作不会在本地缓存值上执行。</p>
      )}
      {error && (
        <p role="alert" className="inline-message error">
          {error}
        </p>
      )}
      {notice && (
        <p role="status" className="inline-message info">
          {notice}
        </p>
      )}
      {[
        {
          title: '轮径与轮距',
          note: '描述车轮尺寸与间距，写入后手动重启底盘。',
          fields: fields.filter((field) =>
            ['wheel_diameter', 'wheel_distance'].includes(field.key),
          ),
        },
        {
          title: '编码器',
          note: '描述减速传动与每转脉冲数，写入后手动重启底盘。',
          fields: fields.filter((field) => ['reducate_ration', 'pulse_ration'].includes(field.key)),
        },
        {
          title: '速度控制 PID',
          note: '控制电机调节与输出上限，写入后实时应用并回读。',
          fields: fields.filter((field) => !field.restart),
        },
      ].map((group) => (
        <section className="chassis-parameter-group" key={group.title} aria-label={group.title}>
          <h4>{group.title}</h4>
          <p className="muted-text">{group.note}</p>
          <div className="chassis-parameter-grid">
            {group.fields.map((field) => {
              const original = values[field.key]
              const draft = drafts[field.key] ?? original ?? ''
              const dirty = original !== undefined && draft !== original
              return (
                <div className="chassis-parameter-row" key={field.key}>
                  <div className="chassis-parameter-field">
                    <div className="chassis-parameter-heading">
                      <strong>{field.label}</strong>
                      <small>
                        {field.unit === '—' ? '无量纲' : field.unit}
                        {field.restart ? ' · 重启后生效' : ' · 实时应用'}
                      </small>
                    </div>
                    <div className="chassis-current-value" id={`chassis-current-${field.key}`}>
                      <span>当前值</span>
                      <strong>
                        {original === undefined
                          ? '尚未读取'
                          : `${original} ${field.unit === '—' ? '无量纲' : field.unit}`}
                      </strong>
                    </div>
                    <label>
                      <span className="chassis-draft-label">
                        待写入值
                        <small className={dirty ? 'is-modified' : ''}>
                          {original === undefined
                            ? '先读取参数'
                            : dirty
                              ? '已修改 · 尚未写入'
                              : '与当前值一致'}
                        </small>
                      </span>
                      <input
                        aria-label={field.label}
                        type="number"
                        min={field.min}
                        max={field.max}
                        step={field.step}
                        disabled={busy || !robot.connected || original === undefined}
                        value={draft}
                        placeholder="先读取参数"
                        aria-describedby={`chassis-current-${field.key} chassis-range-${field.key}`}
                        onChange={(event) =>
                          setDrafts((current) => ({ ...current, [field.key]: event.target.value }))
                        }
                      />
                      <small id={`chassis-range-${field.key}`} className="chassis-range">
                        范围 {field.min}–{field.max}
                        {field.unit === '—' ? '' : ` ${field.unit}`}
                      </small>
                    </label>
                  </div>
                  <button
                    className="secondary-button"
                    disabled={busy || !robot.connected || !dirty}
                    onClick={() => void write(field.key)}
                  >
                    写入
                  </button>
                </div>
              )
            })}
          </div>
        </section>
      ))}
      <details className="chassis-technical">
        <summary>固件与接口配置说明</summary>
        <p className="muted-text">
          当前固件须更新并烧录新接口；轮距、轮径、减速比和脉冲比写入后须手动重启底盘。PID
          写入成功后客户端还会回读确认。若服务接口缺失，请先运行仓库中的{' '}
          <code>desktop_app/ros/build-interfaces.sh</code>。
        </p>
        <p className="muted-text">只开放 PID 与运动学白名单参数，不读取或显示 Wi‑Fi 和网络凭据。</p>
      </details>
    </div>
  )
}
