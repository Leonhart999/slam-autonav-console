// Synthetic navigation data. No ROS or device connection.
export function installTaskFixture() {
  let state = {
    bridge: 'ready',
    connected: true,
    config: {
      workspace: '/tmp/synthetic',
      robotIp: '127.0.0.1',
      localIp: '127.0.0.1',
      agentPort: 18888,
      domainId: 187,
    },
    odom: { fresh: true, valid: true, ageMs: 10, hz: 20 },
    scan: { fresh: true, valid: true, ageMs: 10, hz: 10 },
    pose: { x: 0, y: 0, yaw: 0, linear: 0, angular: 0 },
    nearest: 1,
    armed: false,
    canArm: true,
    blockReason: '',
    stopReason: '',
    command: { linear: 0, angular: 0 },
    services: { agent: 'external', lidar: 'external' },
    limits: { linear: 0.1, angular: 0.4, clearance: 0.2 },
    logs: [],
    mapping: {
      status: 'idle',
      error: '',
      unsaved: false,
      saving: false,
      hasMap: false,
      mapFresh: false,
      mapAgeMs: null,
      pose: null,
      mapsDirectory: '/tmp/maps',
      lastSaved: null,
      startBlockReason: '',
    },
    navigation: {
      status: 'idle',
      error: '',
      autoStatus: 'idle',
      autoMessage: '',
      mapPath: null,
      mapRevision: null,
      filterRevision: 'regions-v1',
      confirmed: false,
      pose: null,
      scanPoints: [],
      path: [],
      canConfirm: false,
      localizationReason: '请先启动定位',
      canNavigate: false,
      blockReason: '请先启动定位',
      task: null,
      history: [],
      historyError: '',
    },
  }
  const listeners = new Set()
  const nav = (patch) => {
    state = { ...state, navigation: { ...state.navigation, ...patch } }
    listeners.forEach((fn) => fn(state))
  }
  const documentData = () => {
    const canvas = document.createElement('canvas')
    canvas.width = 80
    canvas.height = 80
    const ctx = canvas.getContext('2d')
    ctx.fillStyle = '#000'
    ctx.fillRect(0, 0, 80, 80)
    ctx.fillStyle = '#fefefe'
    ctx.fillRect(1, 1, 78, 78)
    return {
      path: '/tmp/maps/map.yaml',
      regionsPath: '/tmp/maps/regions.json',
      mapRevision: 'map-v1',
      revision: 'regions-v1',
      issues: [],
      frame: {
        revision: 1,
        contentId: 'map-v1',
        width: 80,
        height: 80,
        resolution: 0.05,
        origin: { x: -2, y: -1, yaw: 0 },
        image: canvas.toDataURL(),
      },
      regions: [
        {
          id: 'a',
          name: '工作区',
          polygon: [
            [0.1, -0.4],
            [1.3, -0.4],
            [1.3, 0.5],
            [0.1, 0.5],
          ],
          target: { x: 0.5, y: 0, yaw: 0 },
        },
        {
          id: 'b',
          name: '未设置点',
          polygon: [
            [-1, 1],
            [0, 1],
            [0, 2],
            [-1, 2],
          ],
          target: null,
        },
      ],
    }
  }
  window.testTasks = {
    nav,
    goals: [],
    initials: [],
    cancels: 0,
    reject: false,
    cameraIp: (cameraIp) => {
      state = { ...state, config: { ...state.config, cameraIp } }
      listeners.forEach((fn) => fn(state))
    },
  }
  window.desktop = {
    getBagState: async () => ({ enabled: false, active: null, records: [] }),
    configureBag: async () => {},
    cancelBagReplay: async () => {},
    getAppInfo: async () => ({ name: 'fanmao', version: 'test', platform: 'linux' }),
    getRobotState: async () => state,
    onRobotState: (fn) => {
      listeners.add(fn)
      return () => listeners.delete(fn)
    },
    stopRobot: async () => {},
    setRegionsDirty: () => {},
    getMap: async () => null,
    onMap: () => () => {},
    listRegionMaps: async () => [
      { path: '/tmp/maps/map.yaml', name: '合成房间 / map.yaml', modified: 0 },
    ],
    loadRegions: async () => documentData(),
    startNavigation: async (path, mapRevision, automatic = false) =>
      nav({
        status: 'localizing',
        mapPath: path,
        mapRevision,
        localizationReason: '请设置初始位置',
        autoStatus: automatic ? 'requesting' : 'idle',
        autoMessage: automatic ? '正在请求全局定位，小车不会自动运动' : '',
      }),
    autoLocalize: async () =>
      nav({
        autoStatus: 'requesting',
        autoMessage: '正在请求全局定位',
        canConfirm: false,
        confirmed: false,
      }),
    setInitialPose: async (pose) => {
      window.testTasks.initials.push(pose)
      nav({
        autoStatus: 'idle',
        autoMessage: '',
        canConfirm: true,
        localizationReason: '',
        pose,
        scanPoints: [
          [-1.95, 0],
          [-1.95, 0.5],
          [-1.95, 1],
          [1.95, 0],
          [1.95, 0.5],
          [1.95, 1],
        ],
      })
    },
    confirmLocalization: async () =>
      nav({ status: 'ready', confirmed: true, canNavigate: true, blockReason: '' }),
    sendNavigationGoal: async (goal) => {
      window.testTasks.goals.push(goal)
      if (window.testTasks.reject) throw new Error('区域文件已变化，请重新加载目标')
      nav({
        canNavigate: false,
        task: {
          id: `task-${window.testTasks.goals.length}`,
          name: goal.regionName ?? '临时目标',
          mapPath: goal.path,
          status: 'running',
          target: goal.target ?? { x: 0.5, y: 0, yaw: 0 },
          timeout: goal.timeout,
          startedAt: Date.now(),
          endedAt: null,
          distance: 0.5,
          elapsed: 1.2,
          recoveries: 0,
          message: '正在导航',
        },
        path: [
          [0, 0],
          [0.25, 0.05],
          [0.5, 0],
        ],
      })
      return 'task-1'
    },
    cancelNavigation: async () => {
      window.testTasks.cancels++
      nav({ task: { ...state.navigation.task, status: 'cancelling', message: '正在停止' } })
    },
    stopNavigation: async () =>
      nav({
        status: 'idle',
        autoStatus: 'idle',
        autoMessage: '',
        confirmed: false,
        canNavigate: false,
        canConfirm: false,
        pose: null,
        scanPoints: [],
        path: [],
      }),
  }
}
