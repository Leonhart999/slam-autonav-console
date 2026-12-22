// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from warehouse_robot_interfaces:action/RunScenario.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__RUN_SCENARIO__STRUCT_H_
#define WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__RUN_SCENARIO__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'scenario_file'
// Member 'result_dir'
#include "rosidl_runtime_c/string.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_Goal
{
  rosidl_runtime_c__String scenario_file;
  rosidl_runtime_c__String result_dir;
  uint32_t repeats;
} warehouse_robot_interfaces__action__RunScenario_Goal;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_Goal.
typedef struct warehouse_robot_interfaces__action__RunScenario_Goal__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_Goal * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_Goal__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'report_path'
// Member 'message'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_Result
{
  bool success;
  rosidl_runtime_c__String report_path;
  rosidl_runtime_c__String message;
} warehouse_robot_interfaces__action__RunScenario_Result;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_Result.
typedef struct warehouse_robot_interfaces__action__RunScenario_Result__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_Result * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_Result__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'stage'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_Feedback
{
  rosidl_runtime_c__String stage;
  float progress;
  uint32_t iteration;
} warehouse_robot_interfaces__action__RunScenario_Feedback;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_Feedback.
typedef struct warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_Feedback * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'goal_id'
#include "unique_identifier_msgs/msg/detail/uuid__struct.h"
// Member 'goal'
#include "warehouse_robot_interfaces/action/detail/run_scenario__struct.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_SendGoal_Request
{
  unique_identifier_msgs__msg__UUID goal_id;
  warehouse_robot_interfaces__action__RunScenario_Goal goal;
} warehouse_robot_interfaces__action__RunScenario_SendGoal_Request;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_SendGoal_Request.
typedef struct warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_SendGoal_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_SendGoal_Response
{
  bool accepted;
  builtin_interfaces__msg__Time stamp;
} warehouse_robot_interfaces__action__RunScenario_SendGoal_Response;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_SendGoal_Response.
typedef struct warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_SendGoal_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'goal_id'
// already included above
// #include "unique_identifier_msgs/msg/detail/uuid__struct.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_GetResult_Request
{
  unique_identifier_msgs__msg__UUID goal_id;
} warehouse_robot_interfaces__action__RunScenario_GetResult_Request;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_GetResult_Request.
typedef struct warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_GetResult_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'result'
// already included above
// #include "warehouse_robot_interfaces/action/detail/run_scenario__struct.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_GetResult_Response
{
  int8_t status;
  warehouse_robot_interfaces__action__RunScenario_Result result;
} warehouse_robot_interfaces__action__RunScenario_GetResult_Response;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_GetResult_Response.
typedef struct warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_GetResult_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'goal_id'
// already included above
// #include "unique_identifier_msgs/msg/detail/uuid__struct.h"
// Member 'feedback'
// already included above
// #include "warehouse_robot_interfaces/action/detail/run_scenario__struct.h"

/// Struct defined in action/RunScenario in the package warehouse_robot_interfaces.
typedef struct warehouse_robot_interfaces__action__RunScenario_FeedbackMessage
{
  unique_identifier_msgs__msg__UUID goal_id;
  warehouse_robot_interfaces__action__RunScenario_Feedback feedback;
} warehouse_robot_interfaces__action__RunScenario_FeedbackMessage;

// Struct for a sequence of warehouse_robot_interfaces__action__RunScenario_FeedbackMessage.
typedef struct warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence
{
  warehouse_robot_interfaces__action__RunScenario_FeedbackMessage * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__RUN_SCENARIO__STRUCT_H_
