// Explicit browser fixture; no camera network traffic or robot hardware.
export function installCameraFixture() {
  let state = { session: 0, status: 'idle', ip: '', message: '', fps: 0, lastFrameAt: null }
  const states = new Set(),
    frames = new Set()
  const update = (patch) => {
    state = { ...state, ...patch }
    states.forEach((fn) => fn(state))
  }
  const canvas = document.createElement('canvas')
  canvas.width = 640
  canvas.height = 480
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#687a86'
  ctx.fillRect(0, 0, 640, 480)
  ctx.fillStyle = '#b3bdc4'
  ctx.beginPath()
  ctx.moveTo(0, 480)
  ctx.lineTo(250, 200)
  ctx.lineTo(390, 200)
  ctx.lineTo(640, 480)
  ctx.fill()
  ctx.fillStyle = '#3d4f58'
  ctx.fillRect(40, 80, 140, 190)
  ctx.fillRect(460, 80, 140, 190)
  ctx.fillStyle = '#fff'
  ctx.font = '20px sans-serif'
  ctx.fillText('SIMULATED CAMERA · 640 × 480', 130, 440)
  let sequence = 0
  window.testCamera = {
    starts: 0,
    stops: 0,
    update,
    emit: () =>
      frames.forEach((fn) =>
        fn({ session: state.session, sequence: ++sequence, image: canvas.toDataURL('image/jpeg') }),
      ),
  }
  Object.assign(window.desktop, {
    getCameraState: async () => state,
    startCamera: async () => {
      window.testCamera.starts++
      update({
        session: state.session + 1,
        status: 'connecting',
        ip: '192.168.1.20',
        message: '正在连接摄像头…',
        lastFrameAt: null,
        fps: 0,
      })
    },
    stopCamera: async () => {
      window.testCamera.stops++
      update({
        session: state.session + 1,
        status: 'idle',
        ip: '',
        lastFrameAt: null,
        fps: 0,
        message: '',
      })
    },
    onCameraState: (fn) => {
      states.add(fn)
      return () => states.delete(fn)
    },
    onCameraFrame: (fn) => {
      frames.add(fn)
      return () => frames.delete(fn)
    },
    acknowledgeCameraFrame: (session, seq, valid) => {
      if (session === state.session && seq === sequence && valid)
        update({ status: 'live', fps: 10, lastFrameAt: Date.now(), message: '' })
    },
  })
}
