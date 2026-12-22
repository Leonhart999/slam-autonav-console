// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/MissionMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'mission_id'
// Member 'final_state'
// Member 'scenario_name'
// Member 'map_id'
// Member 'map_checksum'
// Member 'configuration_id'
// Member 'configuration_checksum'
// Member 'run_mode'
// Member 'hardware_profile'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/MissionMetrics in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__MissionMetrics
{
  rosidl_runtime_c__String mission_id;
  rosidl_runtime_c__String final_state;
  uint16_t error_code;
  double duration_sec;
  double distance_m;
  uint32_t safety_event_count;
  uint32_t retry_count;
  rosidl_runtime_c__String scenario_name;
  rosidl_runtime_c__String map_id;
  rosidl_runtime_c__String map_checksum;
  rosidl_runtime_c__String configuration_id;
  rosidl_runtime_c__String configuration_checksum;
  rosidl_runtime_c__String run_mode;
  rosidl_runtime_c__String hardware_profile;
  uint32_t recovery_count;
  uint64_t fault_seed;
  uint64_t transport_dropped_count;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__MissionMetrics;

// Struct for a sequence of warehouse_robot_interfaces__msg__MissionMetrics.
typedef struct warehouse_robot_interfaces__msg__MissionMetrics__Sequence
{
  warehouse_robot_interfaces__msg__MissionMetrics * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__MissionMetrics__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__STRUCT_H_
