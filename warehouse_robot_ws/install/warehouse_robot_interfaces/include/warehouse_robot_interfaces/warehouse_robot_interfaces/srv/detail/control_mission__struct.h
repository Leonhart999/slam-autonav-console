// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:srv/ControlMission.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Constant 'PAUSE'.
enum
{
  warehouse_robot_interfaces__srv__ControlMission_Request__PAUSE = 1
};

/// Constant 'RESUME'.
enum
{
  warehouse_robot_interfaces__srv__ControlMission_Request__RESUME = 2
};

/// Constant 'CANCEL'.
enum
{
  warehouse_robot_interfaces__srv__ControlMission_Request__CANCEL = 3
};

// Include directives for member types
// Member 'mission_id'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/ControlMission in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ControlMission_Request
{
  rosidl_runtime_c__String mission_id;
  uint8_t command;
} warehouse_robot_interfaces__srv__ControlMission_Request;

// Struct for a sequence of warehouse_robot_interfaces__srv__ControlMission_Request.
typedef struct warehouse_robot_interfaces__srv__ControlMission_Request__Sequence
{
  warehouse_robot_interfaces__srv__ControlMission_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ControlMission_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'message'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in srv/ControlMission in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ControlMission_Response
{
  bool accepted;
  uint8_t state;
  rosidl_runtime_c__String message;
} warehouse_robot_interfaces__srv__ControlMission_Response;

// Struct for a sequence of warehouse_robot_interfaces__srv__ControlMission_Response.
typedef struct warehouse_robot_interfaces__srv__ControlMission_Response__Sequence
{
  warehouse_robot_interfaces__srv__ControlMission_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ControlMission_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__STRUCT_H_
