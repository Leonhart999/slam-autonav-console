// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/MissionStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_STATUS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_STATUS__STRUCT_H_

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
  warehouse_robot_interfaces__msg__MissionStatus__STATE_IDLE = 0
};

/// Constant 'STATE_RUNNING'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__STATE_RUNNING = 1
};

/// Constant 'STATE_PAUSED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__STATE_PAUSED = 2
};

/// Constant 'STATE_COMPLETED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__STATE_COMPLETED = 3
};

/// Constant 'STATE_CANCELED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__STATE_CANCELED = 4
};

/// Constant 'STATE_FAILED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__STATE_FAILED = 5
};

/// Constant 'STATE_REJECTED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__STATE_REJECTED = 6
};

/// Constant 'ERROR_NONE'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_NONE = 0
};

/// Constant 'ERROR_BUSY'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_BUSY = 100
};

/// Constant 'ERROR_ODOMETRY_UNAVAILABLE'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_ODOMETRY_UNAVAILABLE = 101
};

/// Constant 'ERROR_MAP_UNAVAILABLE'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_MAP_UNAVAILABLE = 102
};

/// Constant 'ERROR_LOCALIZATION_UNAVAILABLE'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_LOCALIZATION_UNAVAILABLE = 103
};

/// Constant 'ERROR_LOW_BATTERY'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_LOW_BATTERY = 104
};

/// Constant 'ERROR_TARGET_INVALID'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_TARGET_INVALID = 105
};

/// Constant 'ERROR_HARDWARE_UNAVAILABLE'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_HARDWARE_UNAVAILABLE = 106
};

/// Constant 'ERROR_NAV2_UNAVAILABLE'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_NAV2_UNAVAILABLE = 200
};

/// Constant 'ERROR_NAV2_REJECTED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_NAV2_REJECTED = 201
};

/// Constant 'ERROR_NAV2_FAILED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_NAV2_FAILED = 202
};

/// Constant 'ERROR_NAVIGATION_TIMEOUT'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_NAVIGATION_TIMEOUT = 203
};

/// Constant 'ERROR_CRITICAL_BATTERY'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_CRITICAL_BATTERY = 204
};

/// Constant 'ERROR_SAFETY_STOP'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_SAFETY_STOP = 205
};

/// Constant 'ERROR_NAVIGATION_STALLED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_NAVIGATION_STALLED = 206
};

/// Constant 'ERROR_CANCELED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_CANCELED = 300
};

/// Constant 'ERROR_CONTROL_REJECTED'.
enum
{
  warehouse_robot_interfaces__msg__MissionStatus__ERROR_CONTROL_REJECTED = 301
};

// Include directives for member types
// Member 'mission_id'
// Member 'state_label'
// Member 'stage'
// Member 'error_message'
#include "rosidl_runtime_c/string.h"
// Member 'current_pose'
#include "geometry_msgs/msg/detail/pose2_d__struct.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/MissionStatus in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__MissionStatus
{
  rosidl_runtime_c__String mission_id;
  uint8_t state;
  rosidl_runtime_c__String state_label;
  rosidl_runtime_c__String stage;
  float progress;
  uint16_t error_code;
  rosidl_runtime_c__String error_message;
  uint16_t retry_count;
  geometry_msgs__msg__Pose2D current_pose;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__MissionStatus;

// Struct for a sequence of warehouse_robot_interfaces__msg__MissionStatus.
typedef struct warehouse_robot_interfaces__msg__MissionStatus__Sequence
{
  warehouse_robot_interfaces__msg__MissionStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__MissionStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_STATUS__STRUCT_H_
