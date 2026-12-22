import { useFleetDialog } from './useFleetDialog'
import { useState } from 'react'
import { X } from 'lucide-react'
import type { FleetMode, FleetVehicle } from '../../../../shared/fleet'
export default function VehicleEditor({
  initial,
  index,
  mode,
  onSave,
  onClose,
}: {
  initial?: FleetVehicle
  index: number
  mode: FleetMode
  onSave: (v: FleetVehicle) => Promise<void>
  onClose: () => void
}) {
  const [v, setV] = useState<FleetVehicle>(
    () =>
      initial ?? {
        id: `fishbot-${String(index + 1).padStart(3, '0')}`,
        name: `FishBot ${String(index + 1).padStart(3, '0')}`,
        mode,
        domainId: index + 11,
        agentPort: 18000 + index * 10,
        lidarPort: 18001 + index * 10,
        robotIp: '',
        lidarIp: '',
        workspace: '',
      },
  )
  const [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  const dialog = useFleetDialog(onClose, busy)
  return (
    <div className="dialog-backdrop">
      <section
        {...dialog}
        role="dialog"
        aria-modal="true"
        aria-label="登记车队车辆"
        className="desktop-dialog fleet-vehicle-editor"
      >
        <header>
          <div>
            <h2>{initial ? '编辑车辆' : '登记车辆'}</h2>
            <p>配置车辆身份与主机连接</p>
          </div>
          <button
            className="icon-button"
            aria-label="关闭车辆登记"
            disabled={busy}
            onClick={onClose}
          >
            <X size={18} />
          </button>
        </header>
        <form
          onSubmit={(e) => {
            e.preventDefault()
            setError('')
            setBusy(true)
            void onSave(v)
              .then(onClose)
              .catch((e) => setError(String(e)))
              .finally(() => setBusy(false))
          }}
        >
          <div className="fleet-editor-body">
            <div className="fleet-form-grid">
              <label>
                车辆编号
                <input
                  value={v.id}
                  disabled={!!initial}
                  pattern="[a-zA-Z0-9_-]{1,40}"
                  required
                  onChange={(e) => setV({ ...v, id: e.target.value })}
                />
              </label>
              <label>
                车辆名称
                <input
                  value={v.name}
                  required
                  maxLength={40}
                  onChange={(e) => setV({ ...v, name: e.target.value })}
                />
              </label>
              <label>
                类型
                <input readOnly value={v.mode === 'simulated' ? '模拟车辆' : '真实 FishBot'} />
              </label>
            </div>
            {v.mode === 'real' && (
              <>
                <p className="muted-text">
                  请为每台车配置独立 Domain
                  和接入端口；底盘、雷达板端必须指向本机对应端口，客户端不会修改或刷写板端。
                </p>
                <div className="fleet-form-grid">
                  <label>
                    底盘 IP
                    <input
                      value={v.robotIp}
                      required
                      onChange={(e) => setV({ ...v, robotIp: e.target.value.trim() })}
                    />
                  </label>
                  <label>
                    雷达 IP
                    <input
                      value={v.lidarIp}
                      required
                      onChange={(e) => setV({ ...v, lidarIp: e.target.value.trim() })}
                    />
                  </label>
                  <label>
                    ROS Domain
                    <input
                      type="number"
                      min="1"
                      max="101"
                      value={v.domainId}
                      onChange={(e) => setV({ ...v, domainId: Number(e.target.value) })}
                    />
                  </label>
                  <label>
                    Agent UDP 端口
                    <input
                      type="number"
                      min="1024"
                      max="65535"
                      value={v.agentPort}
                      onChange={(e) => setV({ ...v, agentPort: Number(e.target.value) })}
                    />
                  </label>
                  <label>
                    雷达 TCP 端口
                    <input
                      type="number"
                      min="1024"
                      max="65535"
                      value={v.lidarPort}
                      onChange={(e) => setV({ ...v, lidarPort: Number(e.target.value) })}
                    />
                  </label>
                  <label className="fleet-field-wide">
                    已安装的底盘工作区
                    <input
                      value={v.workspace}
                      placeholder="例如 /home/ubuntu/fishos/robot_ws"
                      required
                      onChange={(e) => setV({ ...v, workspace: e.target.value })}
                    />
                  </label>
                </div>
              </>
            )}
            {error && (
              <p role="alert" className="inline-message error">
                {error}
              </p>
            )}
          </div>
          <footer>
            <button type="button" className="secondary-button" disabled={busy} onClick={onClose}>
              取消
            </button>
            <button className="primary-button" type="submit" disabled={busy}>
              保存车辆
            </button>
          </footer>
        </form>
      </section>
    </div>
  )
}
