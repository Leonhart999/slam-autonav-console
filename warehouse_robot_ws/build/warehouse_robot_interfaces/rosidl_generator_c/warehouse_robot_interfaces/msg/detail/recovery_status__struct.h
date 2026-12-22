// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/RecoveryStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Constant 'STATE_IDLE'.
enum
{
  warehouse_robot_interfaces__msg__RecoveryStatus__STATE_IDLE = 0
};

/// Constant 'STATE_RUNNING'.
enum
{
  warehouse_robot_interfaces__msg__RecoveryStatus__STATE_RUNNING = 1
};

/// Constant 'STATE_SUCCEEDED'.
enum
{
  warehouse_robot_interfaces__msg__RecoveryStatus__STATE_SUCCEEDED = 2
};

/// Constant 'STATE_FAILED'.
enum
{
  warehouse_robot_interfaces__msg__RecoveryStatus__STATE_FAILED = 3
};

// Include directives for member types
// Member 'state_label'
// Member 'mission_id'
// Member 'stage'
// Member 'strategy'
// Member 'reason'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/RecoveryStatus in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__RecoveryStatus
{
  uint8_t state;
  rosidl_runtime_c__String state_label;
  rosidl_runtime_c__String mission_id;
  rosidl_runtime_c__String stage;
  rosidl_runtime_c__String strategy;
  uint32_t attempt;
  uint32_t maximum_attempts;
  uint16_t trigger_error_code;
  rosidl_runtime_c__String reason;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__RecoveryStatus;

// Struct for a sequence of warehouse_robot_interfaces__msg__RecoveryStatus.
typedef struct warehouse_robot_interfaces__msg__RecoveryStatus__Sequence
{
  warehouse_robot_interfaces__msg__RecoveryStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__RecoveryStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__STRUCT_H_
