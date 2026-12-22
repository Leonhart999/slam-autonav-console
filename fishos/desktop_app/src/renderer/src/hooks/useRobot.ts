import { useEffect, useState } from 'react'
import { initialRobotState } from '../../../shared/robot'

export function useRobot() {
  const [robot, setRobot] = useState(initialRobotState)
  useEffect(() => {
    const unsubscribe = window.desktop.onRobotState(setRobot)
    void window.desktop.getRobotState().then(setRobot)
    return unsubscribe
  }, [])
  return robot
}
