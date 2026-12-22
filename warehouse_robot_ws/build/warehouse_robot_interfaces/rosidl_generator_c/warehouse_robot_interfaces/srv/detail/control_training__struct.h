// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:srv/ControlTraining.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Constant 'START'.
enum
{
  warehouse_robot_interfaces__srv__ControlTraining_Request__START = 1
};

/// Constant 'COMPLETE_STEP'.
enum
{
  warehouse_robot_interfaces__srv__ControlTraining_Request__COMPLETE_STEP = 2
};

/// Constant 'EVALUATE'.
enum
{
  warehouse_robot_interfaces__srv__ControlTraining_Request__EVALUATE = 3
};

/// Constant 'RESET'.
enum
{
  warehouse_robot_interfaces__srv__ControlTraining_Request__RESET = 4
};

// Include directives for member types
// Member 'experiment_id'
// Member 'student_id'
// Member 'class_batch'
// Member 'evidence_json'
// Member 'output_dir'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/ControlTraining in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ControlTraining_Request
{
  rosidl_runtime_c__String experiment_id;
  uint8_t command;
  rosidl_runtime_c__String student_id;
  rosidl_runtime_c__String class_batch;
  rosidl_runtime_c__String evidence_json;
  rosidl_runtime_c__String output_dir;
} warehouse_robot_interfaces__srv__ControlTraining_Request;

// Struct for a sequence of warehouse_robot_interfaces__srv__ControlTraining_Request.
typedef struct warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence
{
  warehouse_robot_interfaces__srv__ControlTraining_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'result_path'
// Member 'message'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in srv/ControlTraining in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__srv__ControlTraining_Response
{
  bool accepted;
  uint8_t state;
  float score;
  rosidl_runtime_c__String result_path;
  rosidl_runtime_c__String message;
} warehouse_robot_interfaces__srv__ControlTraining_Response;

// Struct for a sequence of warehouse_robot_interfaces__srv__ControlTraining_Response.
typedef struct warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence
{
  warehouse_robot_interfaces__srv__ControlTraining_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__STRUCT_H_
