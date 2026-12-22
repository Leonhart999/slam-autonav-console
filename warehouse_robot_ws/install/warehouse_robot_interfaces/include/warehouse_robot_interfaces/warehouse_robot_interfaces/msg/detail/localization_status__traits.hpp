// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/LocalizationStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/localization_status__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const LocalizationStatus & msg,
  std::ostream & out)
{
  out << "{";
  // member: localized
  {
    out << "localized: ";
    rosidl_generator_traits::value_to_yaml(msg.localized, out);
    out << ", ";
  }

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

  // member: position_variance
  {
    out << "position_variance: ";
    rosidl_generator_traits::value_to_yaml(msg.position_variance, out);
    out << ", ";
  }

  // member: yaw_variance
  {
    out << "yaw_variance: ";
    rosidl_generator_traits::value_to_yaml(msg.yaw_variance, out);
    out << ", ";
  }

  // member: data_age_sec
  {
    out << "data_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.data_age_sec, out);
    out << ", ";
  }

  // member: map_id
  {
    out << "map_id: ";
    rosidl_generator_traits::value_to_yaml(msg.map_id, out);
    out << ", ";
  }

  // member: map_checksum
  {
    out << "map_checksum: ";
    rosidl_generator_traits::value_to_yaml(msg.map_checksum, out);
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
  const LocalizationStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: localized
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "localized: ";
    rosidl_generator_traits::value_to_yaml(msg.localized, out);
    out << "\n";
  }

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

  // member: position_variance
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "position_variance: ";
    rosidl_generator_traits::value_to_yaml(msg.position_variance, out);
    out << "\n";
  }

  // member: yaw_variance
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "yaw_variance: ";
    rosidl_generator_traits::value_to_yaml(msg.yaw_variance, out);
    out << "\n";
  }

  // member: data_age_sec
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "data_age_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.data_age_sec, out);
    out << "\n";
  }

  // member: map_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "map_id: ";
    rosidl_generator_traits::value_to_yaml(msg.map_id, out);
    out << "\n";
  }

  // member: map_checksum
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "map_checksum: ";
    rosidl_generator_traits::value_to_yaml(msg.map_checksum, out);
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

inline std::string to_yaml(const LocalizationStatus & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::msg::LocalizationStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::LocalizationStatus & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::LocalizationStatus>()
{
  return "warehouse_robot_interfaces::msg::LocalizationStatus";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::LocalizationStatus>()
{
  return "warehouse_robot_interfaces/msg/LocalizationStatus";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::LocalizationStatus>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::LocalizationStatus>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::LocalizationStatus>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__TRAITS_HPP_
