// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/TransportFaultStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/transport_fault_status__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const TransportFaultStatus & msg,
  std::ostream & out)
{
  out << "{";
  // member: target
  {
    out << "target: ";
    rosidl_generator_traits::value_to_yaml(msg.target, out);
    out << ", ";
  }

  // member: fault_type
  {
    out << "fault_type: ";
    rosidl_generator_traits::value_to_yaml(msg.fault_type, out);
    out << ", ";
  }

  // member: active
  {
    out << "active: ";
    rosidl_generator_traits::value_to_yaml(msg.active, out);
    out << ", ";
  }

  // member: value
  {
    out << "value: ";
    rosidl_generator_traits::value_to_yaml(msg.value, out);
    out << ", ";
  }

  // member: duration_sec
  {
    out << "duration_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.duration_sec, out);
    out << ", ";
  }

  // member: remaining_sec
  {
    out << "remaining_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_sec, out);
    out << ", ";
  }

  // member: seed
  {
    out << "seed: ";
    rosidl_generator_traits::value_to_yaml(msg.seed, out);
    out << ", ";
  }

  // member: received_count
  {
    out << "received_count: ";
    rosidl_generator_traits::value_to_yaml(msg.received_count, out);
    out << ", ";
  }

  // member: forwarded_count
  {
    out << "forwarded_count: ";
    rosidl_generator_traits::value_to_yaml(msg.forwarded_count, out);
    out << ", ";
  }

  // member: dropped_count
  {
    out << "dropped_count: ";
    rosidl_generator_traits::value_to_yaml(msg.dropped_count, out);
    out << ", ";
  }

  // member: duplicated_count
  {
    out << "duplicated_count: ";
    rosidl_generator_traits::value_to_yaml(msg.duplicated_count, out);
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
  const TransportFaultStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: target
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "target: ";
    rosidl_generator_traits::value_to_yaml(msg.target, out);
    out << "\n";
  }

  // member: fault_type
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "fault_type: ";
    rosidl_generator_traits::value_to_yaml(msg.fault_type, out);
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

  // member: value
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "value: ";
    rosidl_generator_traits::value_to_yaml(msg.value, out);
    out << "\n";
  }

  // member: duration_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "duration_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.duration_sec, out);
    out << "\n";
  }

  // member: remaining_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "remaining_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_sec, out);
    out << "\n";
  }

  // member: seed
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "seed: ";
    rosidl_generator_traits::value_to_yaml(msg.seed, out);
    out << "\n";
  }

  // member: received_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "received_count: ";
    rosidl_generator_traits::value_to_yaml(msg.received_count, out);
    out << "\n";
  }

  // member: forwarded_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "forwarded_count: ";
    rosidl_generator_traits::value_to_yaml(msg.forwarded_count, out);
    out << "\n";
  }

  // member: dropped_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "dropped_count: ";
    rosidl_generator_traits::value_to_yaml(msg.dropped_count, out);
    out << "\n";
  }

  // member: duplicated_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "duplicated_count: ";
    rosidl_generator_traits::value_to_yaml(msg.duplicated_count, out);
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

inline std::string to_yaml(const TransportFaultStatus & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::msg::TransportFaultStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::TransportFaultStatus>()
{
  return "warehouse_robot_interfaces::msg::TransportFaultStatus";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::TransportFaultStatus>()
{
  return "warehouse_robot_interfaces/msg/TransportFaultStatus";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::TransportFaultStatus>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::TransportFaultStatus>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::TransportFaultStatus>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__TRAITS_HPP_
