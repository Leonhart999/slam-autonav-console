// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/FaultState.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'fault_type'
#include "rosidl_runtime_c/string.h"

/// Struct defined in msg/FaultState in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__FaultState
{
  rosidl_runtime_c__String fault_type;
  double value;
  bool active;
} warehouse_robot_interfaces__msg__FaultState;

// Struct for a sequence of warehouse_robot_interfaces__msg__FaultState.
typedef struct warehouse_robot_interfaces__msg__FaultState__Sequence
{
  warehouse_robot_interfaces__msg__FaultState * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__FaultState__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__STRUCT_H_
