// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/FaultState.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/fault_state__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const FaultState & msg,
  std::ostream & out)
{
  out << "{";
  // member: fault_type
  {
    out << "fault_type: ";
    rosidl_generator_traits::value_to_yaml(msg.fault_type, out);
    out << ", ";
  }

  // member: value
  {
    out << "value: ";
    rosidl_generator_traits::value_to_yaml(msg.value, out);
    out << ", ";
  }

  // member: active
  {
    out << "active: ";
    rosidl_generator_traits::value_to_yaml(msg.active, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const FaultState & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: fault_type
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "fault_type: ";
    rosidl_generator_traits::value_to_yaml(msg.fault_type, out);
    out << "\n";
  }

  // member: value
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "value: ";
    rosidl_generator_traits::value_to_yaml(msg.value, out);
    out << "\n";
  }

  // member: active
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "active: ";
    rosidl_generator_traits::value_to_yaml(msg.active, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const FaultState & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::msg::FaultState & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::FaultState & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::FaultState>()
{
  return "warehouse_robot_interfaces::msg::FaultState";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::FaultState>()
{
  return "warehouse_robot_interfaces/msg/FaultState";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::FaultState>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::FaultState>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::FaultState>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__TRAITS_HPP_
