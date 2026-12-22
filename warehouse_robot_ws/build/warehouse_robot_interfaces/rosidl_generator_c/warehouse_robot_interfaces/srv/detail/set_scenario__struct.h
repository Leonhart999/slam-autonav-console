// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:srv/SetScenario.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__SET_SCENARIO__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__SET_SCENARIO__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'scenario_name'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/SetScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__SetScenario_Request
{
  rosidl_runtime_c__String scenario_name;
} warehouse_robot_interfaces__srv__SetScenario_Request;

// Struct for a sequence of warehouse_robot_interfaces__srv__SetScenario_Request.
typedef struct warehouse_robot_interfaces__srv__SetScenario_Request__Sequence
{
  warehouse_robot_interfaces__srv__SetScenario_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__SetScenario_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'active_scenario'
// Member 'message'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in srv/SetScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__SetScenario_Response
{
  bool success;
  rosidl_runtime_c__String active_scenario;
  rosidl_runtime_c__String message;
} warehouse_robot_interfaces__srv__SetScenario_Response;

// Struct for a sequence of warehouse_robot_interfaces__srv__SetScenario_Response.
typedef struct warehouse_robot_interfaces__srv__SetScenario_Response__Sequence
{
  warehouse_robot_interfaces__srv__SetScenario_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__SetScenario_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__SET_SCENARIO__STRUCT_H_
