// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/LocalizationStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Constant 'STATE_UNINITIALIZED'.
enum
{
  warehouse_robot_interfaces__msg__LocalizationStatus__STATE_UNINITIALIZED = 0
};

/// Constant 'STATE_INITIALIZING'.
enum
{
  warehouse_robot_interfaces__msg__LocalizationStatus__STATE_INITIALIZING = 1
};

/// Constant 'STATE_LOCALIZED'.
enum
{
  warehouse_robot_interfaces__msg__LocalizationStatus__STATE_LOCALIZED = 2
};

/// Constant 'STATE_STALE'.
enum
{
  warehouse_robot_interfaces__msg__LocalizationStatus__STATE_STALE = 3
};

/// Constant 'STATE_UNCERTAIN'.
enum
{
  warehouse_robot_interfaces__msg__LocalizationStatus__STATE_UNCERTAIN = 4
};

// Include directives for member types
// Member 'state_label'
// Member 'map_id'
// Member 'map_checksum'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/LocalizationStatus in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__LocalizationStatus
{
  bool localized;
  uint8_t state;
  rosidl_runtime_c__String state_label;
  double position_variance;
  double yaw_variance;
  double data_age_sec;
  rosidl_runtime_c__String map_id;
  rosidl_runtime_c__String map_checksum;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__LocalizationStatus;

// Struct for a sequence of warehouse_robot_interfaces__msg__LocalizationStatus.
typedef struct warehouse_robot_interfaces__msg__LocalizationStatus__Sequence
{
  warehouse_robot_interfaces__msg__LocalizationStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__LocalizationStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__STRUCT_H_
