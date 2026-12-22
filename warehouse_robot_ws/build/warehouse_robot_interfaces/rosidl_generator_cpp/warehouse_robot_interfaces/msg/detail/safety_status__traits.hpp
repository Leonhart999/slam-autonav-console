// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/SafetyStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/safety_status__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const SafetyStatus & msg,
  std::ostream & out)
{
  out << "{";
  // member: command_allowed
  {
    out << "command_allowed: ";
    rosidl_generator_traits::value_to_yaml(msg.command_allowed, out);
    out << ", ";
  }

  // member: latched
  {
    out << "latched: ";
    rosidl_generator_traits::value_to_yaml(msg.latched, out);
    out << ", ";
  }

  // member: reason
  {
    out << "reason: ";
    rosidl_generator_traits::value_to_yaml(msg.reason, out);
    out << ", ";
  }

  // member: emergency_stop
  {
    out << "emergency_stop: ";
    rosidl_generator_traits::value_to_yaml(msg.emergency_stop, out);
    out << ", ";
  }

  // member: bumper_pressed
  {
    out << "bumper_pressed: ";
    rosidl_generator_traits::value_to_yaml(msg.bumper_pressed, out);
    out << ", ";
  }

  // member: localization_required
  {
    out << "localization_required: ";
    rosidl_generator_traits::value_to_yaml(msg.localization_required, out);
    out << ", ";
  }

  // member: scan_age_sec
  {
    out << "scan_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.scan_age_sec, out);
    out << ", ";
  }

  // member: odom_age_sec
  {
    out << "odom_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.odom_age_sec, out);
    out << ", ";
  }

  // member: battery_age_sec
  {
    out << "battery_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.battery_age_sec, out);
    out << ", ";
  }

  // member: localization_age_sec
  {
    out << "localization_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.localization_age_sec, out);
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
  const SafetyStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: command_allowed
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "command_allowed: ";
    rosidl_generator_traits::value_to_yaml(msg.command_allowed, out);
    out << "\n";
  }

  // member: latched
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "latched: ";
    rosidl_generator_traits::value_to_yaml(msg.latched, out);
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

  // member: emergency_stop
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "emergency_stop: ";
    rosidl_generator_traits::value_to_yaml(msg.emergency_stop, out);
    out << "\n";
  }

  // member: bumper_pressed
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "bumper_pressed: ";
    rosidl_generator_traits::value_to_yaml(msg.bumper_pressed, out);
    out << "\n";
  }

  // member: localization_required
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "localization_required: ";
    rosidl_generator_traits::value_to_yaml(msg.localization_required, out);
    out << "\n";
  }

  // member: scan_age_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "scan_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.scan_age_sec, out);
    out << "\n";
  }

  // member: odom_age_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "odom_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.odom_age_sec, out);
    out << "\n";
  }

  // member: battery_age_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "battery_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.battery_age_sec, out);
    out << "\n";
  }

  // member: localization_age_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "localization_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.localization_age_sec, out);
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

inline std::string to_yaml(const SafetyStatus & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::msg::SafetyStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::SafetyStatus & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::SafetyStatus>()
{
  return "warehouse_robot_interfaces::msg::SafetyStatus";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::SafetyStatus>()
{
  return "warehouse_robot_interfaces/msg/SafetyStatus";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::SafetyStatus>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::SafetyStatus>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::SafetyStatus>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__TRAITS_HPP_
