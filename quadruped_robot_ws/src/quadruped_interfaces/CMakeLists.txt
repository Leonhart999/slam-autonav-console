cmake_minimum_required(VERSION 3.8)
project(quadruped_interfaces)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/ElevationMap.msg"
  "msg/EnergyMetrics.msg"
  "msg/ActuatorState.msg"
  "msg/ControlMetrics.msg"
  "msg/CommunicationState.msg"
  "msg/EstimationState.msg"
  "msg/FaultCommand.msg"
  "msg/FootContactState.msg"
  "msg/FootholdPlan.msg"
  "msg/GaitCommand.msg"
  "msg/HmiState.msg"
  "msg/OperatorCommand.msg"
  "msg/PerceptionState.msg"
  "msg/PowerState.msg"
  "msg/ReliabilityState.msg"
  "msg/RobotState.msg"
  "msg/SafetyState.msg"
  "msg/SensorHealthState.msg"
  "srv/InjectFault.srv"
  "srv/SetActuatorProfile.srv"
  "srv/SetControlProfile.srv"
  "srv/SetEnduranceProfile.srv"
  "srv/SetCommunicationProfile.srv"
  "srv/SendOperatorCommand.srv"
  "srv/SetHmiProfile.srv"
  "srv/SetPowerProfile.srv"
  "srv/SetReliabilityProfile.srv"
  "srv/SetSensorProfile.srv"
  "srv/SetPerceptionProfile.srv"
  "srv/SetState.srv"
  DEPENDENCIES std_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
