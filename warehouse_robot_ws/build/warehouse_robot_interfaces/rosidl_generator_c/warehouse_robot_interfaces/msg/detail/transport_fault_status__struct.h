// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/TransportFaultStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'target'
// Member 'fault_type'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/TransportFaultStatus in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__TransportFaultStatus
{
  rosidl_runtime_c__String target;
  rosidl_runtime_c__String fault_type;
  bool active;
  double value;
  double duration_sec;
  double remaining_sec;
  uint64_t seed;
  uint64_t received_count;
  uint64_t forwarded_count;
  uint64_t dropped_count;
  uint64_t duplicated_count;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__TransportFaultStatus;

// Struct for a sequence of warehouse_robot_interfaces__msg__TransportFaultStatus.
typedef struct warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence
{
  warehouse_robot_interfaces__msg__TransportFaultStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__STRUCT_H_
