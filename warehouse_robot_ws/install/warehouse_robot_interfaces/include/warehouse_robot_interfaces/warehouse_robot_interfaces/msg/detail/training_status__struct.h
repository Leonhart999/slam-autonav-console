// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:msg/TrainingStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__STRUCT_H_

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
  warehouse_robot_interfaces__msg__TrainingStatus__STATE_IDLE = 0
};

/// Constant 'STATE_PREPARING'.
enum
{
  warehouse_robot_interfaces__msg__TrainingStatus__STATE_PREPARING = 1
};

/// Constant 'STATE_RUNNING'.
enum
{
  warehouse_robot_interfaces__msg__TrainingStatus__STATE_RUNNING = 2
};

/// Constant 'STATE_EVALUATING'.
enum
{
  warehouse_robot_interfaces__msg__TrainingStatus__STATE_EVALUATING = 3
};

/// Constant 'STATE_PASSED'.
enum
{
  warehouse_robot_interfaces__msg__TrainingStatus__STATE_PASSED = 4
};

/// Constant 'STATE_FAILED'.
enum
{
  warehouse_robot_interfaces__msg__TrainingStatus__STATE_FAILED = 5
};

// Include directives for member types
// Member 'experiment_id'
// Member 'experiment_name'
// Member 'state_label'
// Member 'current_step'
// Member 'result_path'
#include "rosidl_runtime_c/string.h"
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in msg/TrainingStatus in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__msg__TrainingStatus
{
  rosidl_runtime_c__String experiment_id;
  rosidl_runtime_c__String experiment_name;
  uint8_t state;
  rosidl_runtime_c__String state_label;
  rosidl_runtime_c__String current_step;
  float progress;
  float score;
  rosidl_runtime_c__String result_path;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__msg__TrainingStatus;

// Struct for a sequence of warehouse_robot_interfaces__msg__TrainingStatus.
typedef struct warehouse_robot_interfaces__msg__TrainingStatus__Sequence
{
  warehouse_robot_interfaces__msg__TrainingStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__msg__TrainingStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__STRUCT_H_
