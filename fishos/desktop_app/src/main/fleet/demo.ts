import type { FleetPlan, FleetState, FleetStep } from '../../shared/fleet'
export function simulatedVehicles(): FleetState['vehicles'] {
  return Array.from({ length: 5 }, (_, i) => ({
    id: `fishbot-${String(i + 1).padStart(3, '0')}`,
    name: `FishBot ${String(i + 1).padStart(3, '0')}`,
    mode: 'simulated',
    domainId: i + 11,
    agentPort: 18000 + i * 10,
    lidarPort: 18001 + i * 10,
    robotIp: '',
    lidarIp: '',
    workspace: '',
  }))
}
export function demoConfiguration(): Pick<
  FleetState,
  'vehicles' | 'map' | 'stations' | 'resources' | 'plans'
> {
  const pose = (x: number, y: number) => ({ x, y, yaw: 0 })
  const step = (id: string, kind: FleetStep['kind'], name: string, extra: object = {}) =>
    ({ id, kind, name, ...extra }) as FleetStep
  const plan: FleetPlan = {
    id: 'relay',
    name: '入库接力',
    mode: 'simulated',
    timeout: 300,
    lanes: [
      {
        id: 'inbound',
        name: '入库搬运',
        vehicleId: 'auto',
        steps: [
          step('pick', 'navigate', '入库取货', { stationId: 'inbound' }),
          step('load', 'wait', '模拟装货', { seconds: 2 }),
          step('lock', 'acquire', '申请中转区', { resourceId: 'transfer' }),
          step('transfer', 'navigate', '运往中转', { stationId: 'transfer' }),
          step('unload', 'wait', '模拟卸货', { seconds: 3 }),
          step('ready', 'emit', '通知货物就绪', { signal: '货物就绪' }),
          step('exit', 'navigate', '退出中转区', { stationId: 'exit' }),
          step('release', 'release', '释放中转区', { resourceId: 'transfer' }),
          step('clear', 'emit', '通知中转已腾空', { signal: '中转已腾空' }),
          step('home', 'navigate', '返回待命', { stationId: 'home' }),
        ],
      },
      {
        id: 'outbound',
        name: '出库配送',
        vehicleId: 'auto',
        steps: [
          step('waitpoint', 'navigate', '到达等候位', { stationId: 'wait' }),
          step('ready', 'await', '等待货物就绪', { signal: '货物就绪' }),
          step('clear', 'await', '等待中转腾空', { signal: '中转已腾空' }),
          step('lock', 'acquire', '申请中转区', { resourceId: 'transfer' }),
          step('pick', 'navigate', '中转取货', { stationId: 'transfer' }),
          step('load', 'wait', '模拟装货', { seconds: 2 }),
          step('delivery', 'navigate', '出库配送', { stationId: 'outbound' }),
          step('release', 'release', '释放中转区', { resourceId: 'transfer' }),
          step('unload', 'wait', '模拟卸货', { seconds: 2 }),
          step('home', 'navigate', '返回等候位', { stationId: 'wait' }),
        ],
      },
    ],
  }
  return {
    vehicles: simulatedVehicles(),
    map: { path: 'demo', mapRevision: 'demo-v1', revision: 'demo-v1' },
    stations: [
      { id: 'inbound', name: '入库站', pose: pose(1.5, 1.4) },
      { id: 'transfer', name: '中转区', pose: pose(7, 4) },
      { id: 'outbound', name: '出库站', pose: pose(10.5, 6.5) },
      { id: 'wait', name: 'B等候位', pose: pose(7, 1.6) },
      { id: 'exit', name: 'A退出位', pose: pose(9.5, 4) },
      { id: 'home', name: 'A待命位', pose: pose(1.5, 6.5) },
    ],
    resources: [
      {
        id: 'transfer',
        name: '中转区',
        polygon: [
          [6, 3],
          [8, 3],
          [8, 5],
          [6, 5],
        ],
      },
    ],
    plans: [
      plan,
      {
        id: 'independent',
        name: '独立配送',
        mode: 'simulated',
        timeout: 180,
        lanes: [
          {
            id: 'delivery',
            name: '配送',
            vehicleId: 'auto',
            steps: [
              step('go', 'navigate', '前往出库站', { stationId: 'outbound' }),
              step('wait', 'wait', '模拟交付', { seconds: 3 }),
              step('home', 'navigate', '返回待命', { stationId: 'home' }),
            ],
          },
        ],
      },
    ],
  }
}
