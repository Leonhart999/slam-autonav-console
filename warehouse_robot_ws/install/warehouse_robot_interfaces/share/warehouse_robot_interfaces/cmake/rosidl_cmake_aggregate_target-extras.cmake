# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target warehouse_robot_interfaces::warehouse_robot_interfaces
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${warehouse_robot_interfaces_TARGETS}.
if(warehouse_robot_interfaces_TARGETS AND NOT TARGET warehouse_robot_interfaces::warehouse_robot_interfaces)
  add_library(warehouse_robot_interfaces::warehouse_robot_interfaces INTERFACE IMPORTED)
  set_target_properties(warehouse_robot_interfaces::warehouse_robot_interfaces PROPERTIES
    INTERFACE_LINK_LIBRARIES "${warehouse_robot_interfaces_TARGETS}")
endif()
