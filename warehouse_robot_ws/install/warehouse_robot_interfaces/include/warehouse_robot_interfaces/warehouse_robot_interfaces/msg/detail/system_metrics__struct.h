// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/SystemMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'node_name'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/SystemMetrics in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__SystemMetrics
{
  rosidl_runtime_c__String node_name;
  double process_cpu_sec;
  double resident_memory_mib;
  double publish_frequency_hz;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__SystemMetrics;

// Struct for a sequence of warehouse_robot_interfaces__msg__SystemMetrics.
typedef struct warehouse_robot_interfaces__msg__SystemMetrics__Sequence
{
  warehouse_robot_interfaces__msg__SystemMetrics * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__SystemMetrics__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__STRUCT_H_
