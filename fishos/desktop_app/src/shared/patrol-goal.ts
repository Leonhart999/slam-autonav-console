import type { PatrolPlan } from './patrol'
import type { NavigationGoal } from './navigation'
export function patrolGoal(plan: PatrolPlan): NavigationGoal {
  const waypoints = [...(plan.goal.waypoints ?? [])]
  if (plan.parking && waypoints.at(-1)?.regionId !== plan.parking.regionId)
    waypoints.push({ regionId: plan.parking.regionId, dwell: 0, capture: false })
  if (waypoints.length > 20) throw Error('返回停车点后不能超过 20 个站点')
  return { ...plan.goal, repeat: 1, routeName: plan.name, waypoints }
}
