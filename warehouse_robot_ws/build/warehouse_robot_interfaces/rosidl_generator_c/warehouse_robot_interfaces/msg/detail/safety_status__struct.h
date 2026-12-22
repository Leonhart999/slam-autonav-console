// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/SafetyStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'reason'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/SafetyStatus in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__SafetyStatus
{
  bool command_allowed;
  bool latched;
  rosidl_runtime_c__String reason;
  bool emergency_stop;
  bool bumper_pressed;
  bool localization_required;
  double scan_age_sec;
  double odom_age_sec;
  double battery_age_sec;
  double localization_age_sec;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__SafetyStatus;

// Struct for a sequence of warehouse_robot_interfaces__msg__SafetyStatus.
typedef struct warehouse_robot_interfaces__msg__SafetyStatus__Sequence
{
  warehouse_robot_interfaces__msg__SafetyStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__SafetyStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__STRUCT_H_
