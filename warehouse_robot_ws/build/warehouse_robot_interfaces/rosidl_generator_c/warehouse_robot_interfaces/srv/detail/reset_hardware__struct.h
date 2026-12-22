// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:srv/ResetHardware.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_HARDWARE__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_HARDWARE__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/ResetHardware in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ResetHardware_Request
{
  bool clear_health_history;
} warehouse_robot_interfaces__srv__ResetHardware_Request;

// Struct for a sequence of warehouse_robot_interfaces__srv__ResetHardware_Request.
typedef struct warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence
{
  warehouse_robot_interfaces__srv__ResetHardware_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'message'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/ResetHardware in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ResetHardware_Response
{
  bool success;
  rosidl_runtime_c__String message;
} warehouse_robot_interfaces__srv__ResetHardware_Response;

// Struct for a sequence of warehouse_robot_interfaces__srv__ResetHardware_Response.
typedef struct warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence
{
  warehouse_robot_interfaces__srv__ResetHardware_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_HARDWARE__STRUCT_H_
