// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:srv/ExportReport.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__EXPORT_REPORT__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__EXPORT_REPORT__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'output_dir'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/ExportReport in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ExportReport_Request
{
  rosidl_runtime_c__String output_dir;
} warehouse_robot_interfaces__srv__ExportReport_Request;

// Struct for a sequence of warehouse_robot_interfaces__srv__ExportReport_Request.
typedef struct warehouse_robot_interfaces__srv__ExportReport_Request__Sequence
{
  warehouse_robot_interfaces__srv__ExportReport_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ExportReport_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'report_path'
// Member 'message'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in srv/ExportReport in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ExportReport_Response
{
  bool success;
  rosidl_runtime_c__String report_path;
  rosidl_runtime_c__String message;
} warehouse_robot_interfaces__srv__ExportReport_Response;

// Struct for a sequence of warehouse_robot_interfaces__srv__ExportReport_Response.
typedef struct warehouse_robot_interfaces__srv__ExportReport_Response__Sequence
{
  warehouse_robot_interfaces__srv__ExportReport_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ExportReport_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__EXPORT_REPORT__STRUCT_H_
