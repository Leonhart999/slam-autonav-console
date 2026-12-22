// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:action/ExecuteMission.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/action/detail/execute_mission__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'pickup'
// Member 'dropoff'
// Member 'charger'
#include "geometry_msgs/msg/detail/pose2_d__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_Goal & msg,
  std::ostream & out)
{
  out << "{";
  // member: pickup
  {
    out << "pickup: ";
    to_flow_style_yaml(msg.pickup, out);
    out << ", ";
  }

  // member: dropoff
  {
    out << "dropoff: ";
    to_flow_style_yaml(msg.dropoff, out);
    out << ", ";
  }

  // member: charger
  {
    out << "charger: ";
    to_flow_style_yaml(msg.charger, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_Goal & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: pickup
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "pickup:\n";
    to_block_style_yaml(msg.pickup, out, indentation + 2);
  }

  // member: dropoff
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "dropoff:\n";
    to_block_style_yaml(msg.dropoff, out, indentation + 2);
  }

  // member: charger
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "charger:\n";
    to_block_style_yaml(msg.charger, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_Goal & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_Goal & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_Goal & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_Goal>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_Goal";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_Goal>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_Goal";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_Goal>
  : std::integral_constant<bool, has_fixed_size<geometry_msgs::msg::Pose2D>::value> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_Goal>
  : std::integral_constant<bool, has_bounded_size<geometry_msgs::msg::Pose2D>::value> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_Goal>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_Result & msg,
  std::ostream & out)
{
  out << "{";
  // member: success
  {
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
    out << ", ";
  }

  // member: final_state
  {
    out << "final_state: ";
    rosidl_generator_traits::value_to_yaml(msg.final_state, out);
    out << ", ";
  }

  // member: message
  {
    out << "message: ";
    rosidl_generator_traits::value_to_yaml(msg.message, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_Result & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: success
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
    out << "\n";
  }

  // member: final_state
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "final_state: ";
    rosidl_generator_traits::value_to_yaml(msg.final_state, out);
    out << "\n";
  }

  // member: message
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "message: ";
    rosidl_generator_traits::value_to_yaml(msg.message, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_Result & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_Result & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_Result & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_Result>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_Result";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_Result>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_Result";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_Result>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_Result>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_Result>
  : std::true_type {};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'current_pose'
// already included above
// #include "geometry_msgs/msg/detail/pose2_d__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_Feedback & msg,
  std::ostream & out)
{
  out << "{";
  // member: stage
  {
    out << "stage: ";
    rosidl_generator_traits::value_to_yaml(msg.stage, out);
    out << ", ";
  }

  // member: progress
  {
    out << "progress: ";
    rosidl_generator_traits::value_to_yaml(msg.progress, out);
    out << ", ";
  }

  // member: current_pose
  {
    out << "current_pose: ";
    to_flow_style_yaml(msg.current_pose, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_Feedback & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: stage
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "stage: ";
    rosidl_generator_traits::value_to_yaml(msg.stage, out);
    out << "\n";
  }

  // member: progress
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "progress: ";
    rosidl_generator_traits::value_to_yaml(msg.progress, out);
    out << "\n";
  }

  // member: current_pose
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "current_pose:\n";
    to_block_style_yaml(msg.current_pose, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_Feedback & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_Feedback & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_Feedback & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_Feedback>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_Feedback";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_Feedback>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_Feedback";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_Feedback>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_Feedback>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_Feedback>
  : std::true_type {};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'goal_id'
#include "unique_identifier_msgs/msg/detail/uuid__traits.hpp"
// Member 'goal'
#include "warehouse_robot_interfaces/action/detail/execute_mission__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_SendGoal_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: goal_id
  {
    out << "goal_id: ";
    to_flow_style_yaml(msg.goal_id, out);
    out << ", ";
  }

  // member: goal
  {
    out << "goal: ";
    to_flow_style_yaml(msg.goal, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_SendGoal_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: goal_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "goal_id:\n";
    to_block_style_yaml(msg.goal_id, out, indentation + 2);
  }

  // member: goal
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "goal:\n";
    to_block_style_yaml(msg.goal, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_SendGoal_Request & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_SendGoal_Request";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>
  : std::integral_constant<bool, has_fixed_size<unique_identifier_msgs::msg::UUID>::value && has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_Goal>::value> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>
  : std::integral_constant<bool, has_bounded_size<unique_identifier_msgs::msg::UUID>::value && has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_Goal>::value> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_SendGoal_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: accepted
  {
    out << "accepted: ";
    rosidl_generator_traits::value_to_yaml(msg.accepted, out);
    out << ", ";
  }

  // member: stamp
  {
    out << "stamp: ";
    to_flow_style_yaml(msg.stamp, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_SendGoal_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: accepted
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "accepted: ";
    rosidl_generator_traits::value_to_yaml(msg.accepted, out);
    out << "\n";
  }

  // member: stamp
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "stamp:\n";
    to_block_style_yaml(msg.stamp, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_SendGoal_Response & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_SendGoal_Response";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>
  : std::integral_constant<bool, has_fixed_size<builtin_interfaces::msg::Time>::value> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>
  : std::integral_constant<bool, has_bounded_size<builtin_interfaces::msg::Time>::value> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_SendGoal>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_SendGoal";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_SendGoal>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_SendGoal";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal>
  : std::integral_constant<
    bool,
    has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>::value &&
    has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>::value
  >
{
};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal>
  : std::integral_constant<
    bool,
    has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>::value &&
    has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>::value
  >
{
};

template<>
struct is_service<warehouse_robot_interfaces::action::ExecuteMission_SendGoal>
  : std::true_type
{
};

template<>
struct is_service_request<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>
  : std::true_type
{
};

template<>
struct is_service_response<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'goal_id'
// already included above
// #include "unique_identifier_msgs/msg/detail/uuid__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_GetResult_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: goal_id
  {
    out << "goal_id: ";
    to_flow_style_yaml(msg.goal_id, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_GetResult_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: goal_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "goal_id:\n";
    to_block_style_yaml(msg.goal_id, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_GetResult_Request & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_GetResult_Request";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>
  : std::integral_constant<bool, has_fixed_size<unique_identifier_msgs::msg::UUID>::value> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>
  : std::integral_constant<bool, has_bounded_size<unique_identifier_msgs::msg::UUID>::value> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'result'
// already included above
// #include "warehouse_robot_interfaces/action/detail/execute_mission__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_GetResult_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: status
  {
    out << "status: ";
    rosidl_generator_traits::value_to_yaml(msg.status, out);
    out << ", ";
  }

  // member: result
  {
    out << "result: ";
    to_flow_style_yaml(msg.result, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_GetResult_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: status
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "status: ";
    rosidl_generator_traits::value_to_yaml(msg.status, out);
    out << "\n";
  }

  // member: result
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "result:\n";
    to_block_style_yaml(msg.result, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_GetResult_Response & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_GetResult_Response";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>
  : std::integral_constant<bool, has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_Result>::value> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>
  : std::integral_constant<bool, has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_Result>::value> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_GetResult>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_GetResult";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_GetResult>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_GetResult";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult>
  : std::integral_constant<
    bool,
    has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>::value &&
    has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>::value
  >
{
};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult>
  : std::integral_constant<
    bool,
    has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>::value &&
    has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>::value
  >
{
};

template<>
struct is_service<warehouse_robot_interfaces::action::ExecuteMission_GetResult>
  : std::true_type
{
};

template<>
struct is_service_request<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>
  : std::true_type
{
};

template<>
struct is_service_response<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'goal_id'
// already included above
// #include "unique_identifier_msgs/msg/detail/uuid__traits.hpp"
// Member 'feedback'
// already included above
// #include "warehouse_robot_interfaces/action/detail/execute_mission__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

inline void to_flow_style_yaml(
  const ExecuteMission_FeedbackMessage & msg,
  std::ostream & out)
{
  out << "{";
  // member: goal_id
  {
    out << "goal_id: ";
    to_flow_style_yaml(msg.goal_id, out);
    out << ", ";
  }

  // member: feedback
  {
    out << "feedback: ";
    to_flow_style_yaml(msg.feedback, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ExecuteMission_FeedbackMessage & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: goal_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "goal_id:\n";
    to_block_style_yaml(msg.goal_id, out, indentation + 2);
  }

  // member: feedback
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "feedback:\n";
    to_block_style_yaml(msg.feedback, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ExecuteMission_FeedbackMessage & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::action::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::action::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::action::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage & msg)
{
  return warehouse_robot_interfaces::action::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage>()
{
  return "warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage";
}

template<>
inline const char * name<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage>()
{
  return "warehouse_robot_interfaces/action/ExecuteMission_FeedbackMessage";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage>
  : std::integral_constant<bool, has_fixed_size<unique_identifier_msgs::msg::UUID>::value && has_fixed_size<warehouse_robot_interfaces::action::ExecuteMission_Feedback>::value> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage>
  : std::integral_constant<bool, has_bounded_size<unique_identifier_msgs::msg::UUID>::value && has_bounded_size<warehouse_robot_interfaces::action::ExecuteMission_Feedback>::value> {};

template<>
struct is_message<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage>
  : std::true_type {};

}  // namespace rosidl_generator_traits


namespace rosidl_generator_traits
{

template<>
struct is_action<warehouse_robot_interfaces::action::ExecuteMission>
  : std::true_type
{
};

template<>
struct is_action_goal<warehouse_robot_interfaces::action::ExecuteMission_Goal>
  : std::true_type
{
};

template<>
struct is_action_result<warehouse_robot_interfaces::action::ExecuteMission_Result>
  : std::true_type
{
};

template<>
struct is_action_feedback<warehouse_robot_interfaces::action::ExecuteMission_Feedback>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits


#endif  // WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__TRAITS_HPP_
