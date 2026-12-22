// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/HardwareStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__HARDWARE_STATUS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__HARDWARE_STATUS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Constant 'MODE_UNKNOWN'.
enum
{
  warehouse_robot_interfaces__msg__HardwareStatus__MODE_UNKNOWN = 0
};

/// Constant 'MODE_SIL'.
enum
{
  warehouse_robot_interfaces__msg__HardwareStatus__MODE_SIL = 1
};

/// Constant 'MODE_GAZEBO'.
enum
{
  warehouse_robot_interfaces__msg__HardwareStatus__MODE_GAZEBO = 2
};

/// Constant 'MODE_HARDWARE'.
enum
{
  warehouse_robot_interfaces__msg__HardwareStatus__MODE_HARDWARE = 3
};

// Include directives for member types
// Member 'mode_label'
// Member 'profile_name'
// Member 'capabilities'
// Member 'missing_requirements'
// Member 'error_code'
// Member 'error_message'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/HardwareStatus in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__HardwareStatus
{
  uint8_t mode;
  rosidl_runtime_c__String mode_label;
  rosidl_runtime_c__String profile_name;
  bool ready;
  rosidl_runtime_c__String__Sequence capabilities;
  rosidl_runtime_c__String__Sequence missing_requirements;
  rosidl_runtime_c__String error_code;
  rosidl_runtime_c__String error_message;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__HardwareStatus;

// Struct for a sequence of warehouse_robot_interfaces__msg__HardwareStatus.
typedef struct warehouse_robot_interfaces__msg__HardwareStatus__Sequence
{
  warehouse_robot_interfaces__msg__HardwareStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__HardwareStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__HARDWARE_STATUS__STRUCT_H_
