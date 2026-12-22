// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/SystemMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/system_metrics__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const SystemMetrics & msg,
  std::ostream & out)
{
  out << "{";
  // member: node_name
  {
    out << "node_name: ";
    rosidl_generator_traits::value_to_yaml(msg.node_name, out);
    out << ", ";
  }

  // member: process_cpu_sec
  {
    out << "process_cpu_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.process_cpu_sec, out);
    out << ", ";
  }

  // member: resident_memory_mib
  {
    out << "resident_memory_mib: ";
    rosidl_generator_traits::value_to_yaml(msg.resident_memory_mib, out);
    out << ", ";
  }

  // member: publish_frequency_hz
  {
    out << "publish_frequency_hz: ";
    rosidl_generator_traits::value_to_yaml(msg.publish_frequency_hz, out);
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
  const SystemMetrics & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: node_name
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "node_name: ";
    rosidl_generator_traits::value_to_yaml(msg.node_name, out);
    out << "\n";
  }

  // member: process_cpu_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "process_cpu_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.process_cpu_sec, out);
    out << "\n";
  }

  // member: resident_memory_mib
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "resident_memory_mib: ";
    rosidl_generator_traits::value_to_yaml(msg.resident_memory_mib, out);
    out << "\n";
  }

  // member: publish_frequency_hz
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "publish_frequency_hz: ";
    rosidl_generator_traits::value_to_yaml(msg.publish_frequency_hz, out);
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

inline std::string to_yaml(const SystemMetrics & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::msg::SystemMetrics & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::SystemMetrics & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::SystemMetrics>()
{
  return "warehouse_robot_interfaces::msg::SystemMetrics";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::SystemMetrics>()
{
  return "warehouse_robot_interfaces/msg/SystemMetrics";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::SystemMetrics>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::SystemMetrics>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::SystemMetrics>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__TRAITS_HPP_
