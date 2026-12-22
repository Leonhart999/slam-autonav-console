cmake_minimum_required(VERSION 3.8)
project(warehouse_robot_interfaces)

find_package(ament_cmake REQUIRED)
find_package(builtin_interfaces REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/ExecuteMission.action"
  "action/RunScenario.action"
  "msg/FaultState.msg"
  "msg/HardwareStatus.msg"
  "msg/LocalizationStatus.msg"
  "msg/ConfigurationSnapshot.msg"
  "msg/MissionMetrics.msg"
  "msg/MissionStatus.msg"
  "msg/RecoveryStatus.msg"
  "msg/SafetyStatus.msg"
  "msg/SystemMetrics.msg"
  "msg/TrainingStatus.msg"
  "msg/TransportFaultStatus.msg"
  "srv/ApplyTransportFault.srv"
  "srv/ApplyFault.srv"
  "srv/CaptureConfiguration.srv"
  "srv/ClearTransportFault.srv"
  "srv/ClearFault.srv"
  "srv/ControlMission.srv"
  "srv/ControlTraining.srv"
  "srv/ExportReport.srv"
  "srv/ResetHardware.srv"
  "srv/ResetSafety.srv"
  "srv/SetScenario.srv"
  DEPENDENCIES builtin_interfaces geometry_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
