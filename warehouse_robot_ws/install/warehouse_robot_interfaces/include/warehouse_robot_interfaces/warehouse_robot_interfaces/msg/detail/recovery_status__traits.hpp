// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/RecoveryStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/recovery_status__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const RecoveryStatus & msg,
  std::ostream & out)
{
  out << "{";
  // member: state
  {
    out << "state: ";
    rosidl_generator_traits::value_to_yaml(msg.state, out);
    out << ", ";
  }

  // member: state_label
  {
    out << "state_label: ";
    rosidl_generator_traits::value_to_yaml(msg.state_label, out);
    out << ", ";
  }

  // member: mission_id
  {
    out << "mission_id: ";
    rosidl_generator_traits::value_to_yaml(msg.mission_id, out);
    out << ", ";
  }

  // member: stage
  {
    out << "stage: ";
    rosidl_generator_traits::value_to_yaml(msg.stage, out);
    out << ", ";
  }

  // member: strategy
  {
    out << "strategy: ";
    rosidl_generator_traits::value_to_yaml(msg.strategy, out);
    out << ", ";
  }

  // member: attempt
  {
    out << "attempt: ";
    rosidl_generator_traits::value_to_yaml(msg.attempt, out);
    out << ", ";
  }

  // member: maximum_attempts
  {
    out << "maximum_attempts: ";
    rosidl_generator_traits::value_to_yaml(msg.maximum_attempts, out);
    out << ", ";
  }

  // member: trigger_error_code
  {
    out << "trigger_error_code: ";
    rosidl_generator_traits::value_to_yaml(msg.trigger_error_code, out);
    out << ", ";
  }

  // member: reason
  {
    out << "reason: ";
    rosidl_generator_traits::value_to_yaml(msg.reason, out);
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
  const RecoveryStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: state
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "state: ";
    rosidl_generator_traits::value_to_yaml(msg.state, out);
    out << "\n";
  }

  // member: state_label
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "state_label: ";
    rosidl_generator_traits::value_to_yaml(msg.state_label, out);
    out << "\n";
  }

  // member: mission_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "mission_id: ";
    rosidl_generator_traits::value_to_yaml(msg.mission_id, out);
    out << "\n";
  }

  // member: stage
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "stage: ";
    rosidl_generator_traits::value_to_yaml(msg.stage, out);
    out << "\n";
  }

  // member: strategy
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "strategy: ";
    rosidl_generator_traits::value_to_yaml(msg.strategy, out);
    out << "\n";
  }

  // member: attempt
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "attempt: ";
    rosidl_generator_traits::value_to_yaml(msg.attempt, out);
    out << "\n";
  }

  // member: maximum_attempts
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "maximum_attempts: ";
    rosidl_generator_traits::value_to_yaml(msg.maximum_attempts, out);
    out << "\n";
  }

  // member: trigger_error_code
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "trigger_error_code: ";
    rosidl_generator_traits::value_to_yaml(msg.trigger_error_code, out);
    out << "\n";
  }

  // member: reason
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "reason: ";
    rosidl_generator_traits::value_to_yaml(msg.reason, out);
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

inline std::string to_yaml(const RecoveryStatus & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace msg

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::msg::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::msg::RecoveryStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::RecoveryStatus & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::RecoveryStatus>()
{
  return "warehouse_robot_interfaces::msg::RecoveryStatus";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::RecoveryStatus>()
{
  return "warehouse_robot_interfaces/msg/RecoveryStatus";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::RecoveryStatus>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::RecoveryStatus>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::RecoveryStatus>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__TRAITS_HPP_
