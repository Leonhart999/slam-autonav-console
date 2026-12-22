cmake_minimum_required(VERSION 3.8)
project(mower_interfaces)

find_package(ament_cmake REQUIRED)
find_package(builtin_interfaces REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/ExecuteMowingMission.action"
  "msg/CoverageStatus.msg"
  "msg/DynamicObstacle.msg"
  "msg/DynamicObstacleArray.msg"
  "msg/HardwareStatus.msg"
  "msg/LocalizationFaultStatus.msg"
  "msg/MissionMetrics.msg"
  "msg/MissionStatus.msg"
  "msg/NavigationStatus.msg"
  "msg/PerceptionFaultStatus.msg"
  "msg/ProximityStatus.msg"
  "msg/SafetyStatus.msg"
  "msg/VoiceEvent.msg"
  "msg/VoiceStatus.msg"
  "srv/ControlMission.srv"
  "srv/ManageObstacle.srv"
  "srv/PlanCoverage.srv"
  "srv/SetBattery.srv"
  "srv/SetLocalizationFault.srv"
  "srv/SetPerceptionFault.srv"
  DEPENDENCIES builtin_interfaces geometry_msgs nav_msgs std_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
