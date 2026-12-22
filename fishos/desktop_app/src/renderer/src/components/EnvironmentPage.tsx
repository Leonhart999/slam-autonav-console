import { useVision } from './use-vision'
import { useEffect, useRef, useState } from 'react'
import { CheckCircle2, Download, RefreshCw, AlertTriangle } from 'lucide-react'
import type { EnvironmentJob, EnvironmentReport } from '../../../shared/environment'
import type { RobotState } from '../../../shared/robot'

export default function EnvironmentPage({ robot }: { robot: RobotState }) {
  const vision = useVision()
  const [visionReady, setVisionReady] = useState('尚未检查视觉环境')
  const [report, setReport] = useState<EnvironmentReport | null>(null)
  const [checking, setChecking] = useState(false)
  const [job, setJob] = useState<EnvironmentJob | null>(null)
  const [error, setError] = useState('')
  const [review, setReview] = useState(false)
  const [starting, setStarting] = useState(false)
  const previousJob = useRef('idle')
  const blocked =
    robot.connected ||
    robot.bridge === 'starting' ||
    robot.armed ||
    robot.mapping.unsaved ||
    robot.mapping.saving ||
    !['idle', 'error'].includes(robot.mapping.status) ||
    !!robot.navigation.mapPath ||
    !['idle', 'error'].includes(robot.navigation.status)
  const refresh = async () => {
    setChecking(true)
    setError('')
    try {
      setReport(await window.desktop.checkEnvironment())
    } catch (reason) {
      setError(String(reason))
    } finally {
      setChecking(false)
    }
  }
  useEffect(() => {
    let active = true
    window.desktop
      .checkEnvironment()
      .then((value) => {
        if (active) setReport(value)
      })
      .catch((reason) => {
        if (active) setError(String(reason))
      })
    const poll = () =>
      window.desktop
        .getEnvironmentInstallState()
        .then((value) => {
          if (!active) return
          if (previousJob.current === 'running' && value.status !== 'running') {
            void window.desktop
              .checkEnvironment()
              .then((result) => {
                if (active) setReport(result)
              })
              .catch((reason) => {
                if (active) setError(String(reason))
              })
          }
          previousJob.current = value.status
          setJob(value)
        })
        .catch((reason) => {
          if (active) setError(String(reason))
        })
    void poll()
    const timer = setInterval(() => void poll(), 1500)
    return () => {
      active = false
      clearInterval(timer)
    }
  }, [])
  const install = async () => {
    setStarting(true)
    setError('')
    try {
      const result = await window.desktop.installEnvironment()
      previousJob.current = result.status
      setJob(result)
      setReview(false)
    } catch (reason) {
      setError(String(reason))
    } finally {
      setStarting(false)
    }
  }
  const missing = report?.items.filter((item) => item.status === 'missing') ?? []
  const running = starting || job?.status === 'running'
  return (
    <div className="environment-page space-y-3">
      <section className="panel p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-semibold">系统运行环境</h2>
            <p className="mt-1 text-sm text-slate-500">
              {report?.system ?? '正在检查系统…'} · 检查不会启动 ROS 节点或修改系统
            </p>
          </div>
          <div className="flex gap-2">
            <button
              className="secondary-button"
              disabled={checking || running}
              onClick={() => void refresh()}
            >
              <RefreshCw size={15} />
              {checking ? '检查中…' : '重新检查'}
            </button>
            <button
              className="primary-button"
              disabled={!report?.supported || !missing.length || running || checking || blocked}
              onClick={() => setReview(true)}
            >
              <Download size={15} />
              {running ? '安装中…' : '一键安装缺失环境'}
            </button>
          </div>
        </div>
        {blocked && (
          <p className="inline-message info">
            安装前请保存地图和区域、关闭建图与导航环境，并断开设备连接。
          </p>
        )}
        {report && !report.supported && (
          <p role="alert" className="inline-message error">
            自动安装仅支持 Ubuntu 22.04 amd64/arm64，请按文档手动配置其他系统。
          </p>
        )}
        {error && (
          <p role="alert" className="inline-message error">
            {error}
          </p>
        )}
        {report && (
          <div className="mt-3 text-sm">
            <strong className={missing.length ? 'environment-pending' : 'environment-ready'}>
              {missing.length ? `${missing.length} 项环境缺失或检查未通过` : '所有软件环境检查通过'}
            </strong>
            <details className="environment-technical">
              <summary>底盘工作区</summary>
              <code>{report.workspace}</code>
            </details>
          </div>
        )}
      </section>
      {review && (
        <section className="panel p-4" aria-label="安装计划">
          <h2 className="font-semibold">安装计划</h2>
          <p className="my-2 text-sm">
            将重新检查并安装缺失组件：{missing.map((item) => item.label).join('、')}。
          </p>
          <p className="my-2 text-sm">
            安装包已携带检测程序、安装脚本、Agent、雷达与模型源码，以及本地 ROS 依赖索引。全新
            Ubuntu 可从此完成软件环境准备，无需先手动安装 ROS。
          </p>
          <p className="my-2 text-sm">
            需要联网访问 Ubuntu / ROS 软件源；随包资源无需访问 GitHub。系统终端会请求 sudo
            密码；不执行系统升级。缺少 ROS 时使用官方 ROS 源，保留现有 Ubuntu 镜像地址，并启用所需的
            universe 组件。
          </p>
          <p className="my-2 text-sm">
            依赖安装到系统，Agent、雷达和接口编译到用户工作区；已有非托管工作区或版本冲突会停止安装，保留现有文件。不会烧录固件、修改防火墙或设置板端
            Wi-Fi。首次安装后仍需核对板端服务器 IP、UDP 8888、TCP 8889 和 ROS Domain。
          </p>
          <div className="flex gap-2">
            <button
              className="primary-button"
              disabled={blocked || running}
              onClick={() => void install()}
            >
              确认并在终端安装
            </button>
            <button
              className="secondary-button"
              disabled={running}
              onClick={() => setReview(false)}
            >
              取消
            </button>
          </div>
        </section>
      )}
      <section className="panel divide-y divide-slate-200" aria-label="环境检查项目">
        {report?.items.map((item) => (
          <div key={item.id} className="p-4">
            <div className="flex items-center gap-2">
              {item.status === 'ready' ? (
                <CheckCircle2 size={17} className="text-emerald-600" />
              ) : (
                <AlertTriangle size={17} className="text-amber-600" />
              )}
              <h3 className="font-semibold">{item.label}</h3>
              <span className="ml-auto text-sm">
                {item.status === 'ready' ? '已就绪' : '需安装或修复'}
              </span>
            </div>
            <details className="mt-2 text-sm text-slate-500">
              <summary className="cursor-pointer">检查详情</summary>
              <pre className="mt-2 whitespace-pre-wrap break-all">{item.detail}</pre>
            </details>
          </div>
        ))}
      </section>
      {report?.context && (
        <section className="panel p-4">
          <h2 className="font-semibold">网络与系统配置</h2>
          <div className="mt-3 grid gap-3 md:grid-cols-2">
            {report.context.map((item) => (
              <div key={item.label}>
                <h3 className="text-sm font-semibold">{item.label}</h3>
                <pre className="mt-1 whitespace-pre-wrap break-all text-sm text-slate-500">
                  {item.detail}
                </pre>
              </div>
            ))}
          </div>
        </section>
      )}
      {job && job.status !== 'idle' && (
        <section className="panel p-4">
          <h2 className="font-semibold">安装进度</h2>
          <p role="status" className="my-2 text-sm">
            {job.message}
          </p>
          {job.progress && (
            <p className="my-2 text-sm">
              步骤 {job.progress.step} / {job.progress.total} · {job.progress.label}
            </p>
          )}
          <p className="text-sm text-slate-500">{job.logPath}</p>
          <pre className="mt-3 max-h-80 overflow-auto whitespace-pre-wrap break-all bg-slate-900 p-3 text-xs text-slate-100">
            {job.log || '等待系统终端输出…'}
          </pre>
        </section>
      )}
      <section className="panel p-4 environment-vision" aria-label="可选视觉识别环境">
        <h2>可选：本地视觉识别</h2>
        <p className="muted-text">仅使用物体识别时需要；连接设备、建图和导航无需安装。</p>
        <details className="environment-technical">
          <summary>模型与安装说明 · YOLO26s / YOLO26n</summary>
          <p>
            GPU 使用 YOLO26s，CPU 使用 YOLO26n；自动模式优先 GPU。独立 Python 环境，ONNX
            模型随包携带。GPU 安装包含 CUDA/cuDNN 运行库，不修改系统显卡驱动；首次安装需要联网。
          </p>
        </details>
        <p className="environment-vision-status" role="status">
          {visionReady}
        </p>
        <div className="flex gap-2">
          <button
            className="secondary-button"
            onClick={() =>
              void window.desktop
                .checkVision()
                .then((r) => setVisionReady(r.message))
                .catch((e) => setVisionReady(String(e)))
            }
          >
            检查识别环境
          </button>
          {(['cpu', 'gpu'] as const).map((d) => (
            <button
              key={d}
              className="secondary-button"
              disabled={blocked || running || vision.status === 'installing'}
              onClick={() =>
                void window.desktop.installVision(d).catch((e) => setVisionReady(String(e)))
              }
            >
              安装 {d.toUpperCase()} 识别环境
            </button>
          ))}
        </div>
        {(vision.status === 'installing' || vision.status === 'error') && (
          <pre className="vision-install-log">{vision.message}</pre>
        )}
      </section>
      <p className="text-sm text-slate-500">
        软件检查通过不代表硬件已连接；设备供电、Wi-Fi、板端服务器地址和数据状态请在“设备与遥控”中核对。
      </p>
    </div>
  )
}
