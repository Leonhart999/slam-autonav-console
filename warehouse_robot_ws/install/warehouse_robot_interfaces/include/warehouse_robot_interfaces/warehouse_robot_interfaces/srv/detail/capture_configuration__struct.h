// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:srv/CaptureConfiguration.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__STRUCT_H_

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
// Member 'output_dir'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/CaptureConfiguration in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__CaptureConfiguration_Request
{
  rosidl_runtime_c__String reason;
  rosidl_runtime_c__String output_dir;
} warehouse_robot_interfaces__srv__CaptureConfiguration_Request;

// Struct for a sequence of warehouse_robot_interfaces__srv__CaptureConfiguration_Request.
typedef struct warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence
{
  warehouse_robot_interfaces__srv__CaptureConfiguration_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'snapshot_id'
// Member 'snapshot_path'
// Member 'configuration_checksum'
// Member 'message'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in srv/CaptureConfiguration in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__CaptureConfiguration_Response
{
  bool success;
  rosidl_runtime_c__String snapshot_id;
  rosidl_runtime_c__String snapshot_path;
  rosidl_runtime_c__String configuration_checksum;
  rosidl_runtime_c__String message;
} warehouse_robot_interfaces__srv__CaptureConfiguration_Response;

// Struct for a sequence of warehouse_robot_interfaces__srv__CaptureConfiguration_Response.
typedef struct warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence
{
  warehouse_robot_interfaces__srv__CaptureConfiguration_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__STRUCT_H_
