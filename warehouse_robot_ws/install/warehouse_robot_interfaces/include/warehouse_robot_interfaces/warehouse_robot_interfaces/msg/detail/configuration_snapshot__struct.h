// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/ConfigurationSnapshot.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'snapshot_id'
// Member 'schema_version'
// Member 'software_version'
// Member 'git_commit'
// Member 'run_mode'
// Member 'profile_name'
// Member 'map_id'
// Member 'map_checksum'
// Member 'configuration_checksum'
// Member 'snapshot_path'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/ConfigurationSnapshot in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__ConfigurationSnapshot
{
  rosidl_runtime_c__String snapshot_id;
  rosidl_runtime_c__String schema_version;
  rosidl_runtime_c__String software_version;
  rosidl_runtime_c__String git_commit;
  rosidl_runtime_c__String run_mode;
  rosidl_runtime_c__String profile_name;
  rosidl_runtime_c__String map_id;
  rosidl_runtime_c__String map_checksum;
  rosidl_runtime_c__String configuration_checksum;
  rosidl_runtime_c__String snapshot_path;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__ConfigurationSnapshot;

// Struct for a sequence of warehouse_robot_interfaces__msg__ConfigurationSnapshot.
typedef struct warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence
{
  warehouse_robot_interfaces__msg__ConfigurationSnapshot * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__STRUCT_H_
