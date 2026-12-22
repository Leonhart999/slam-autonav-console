// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/ConfigurationSnapshot.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/configuration_snapshot__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const ConfigurationSnapshot & msg,
  std::ostream & out)
{
  out << "{";
  // member: snapshot_id
  {
    out << "snapshot_id: ";
    rosidl_generator_traits::value_to_yaml(msg.snapshot_id, out);
    out << ", ";
  }

  // member: schema_version
  {
    out << "schema_version: ";
    rosidl_generator_traits::value_to_yaml(msg.schema_version, out);
    out << ", ";
  }

  // member: software_version
  {
    out << "software_version: ";
    rosidl_generator_traits::value_to_yaml(msg.software_version, out);
    out << ", ";
  }

  // member: git_commit
  {
    out << "git_commit: ";
    rosidl_generator_traits::value_to_yaml(msg.git_commit, out);
    out << ", ";
  }

  // member: run_mode
  {
    out << "run_mode: ";
    rosidl_generator_traits::value_to_yaml(msg.run_mode, out);
    out << ", ";
  }

  // member: profile_name
  {
    out << "profile_name: ";
    rosidl_generator_traits::value_to_yaml(msg.profile_name, out);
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

  // member: configuration_checksum
  {
    out << "configuration_checksum: ";
    rosidl_generator_traits::value_to_yaml(msg.configuration_checksum, out);
    out << ", ";
  }

  // member: snapshot_path
  {
    out << "snapshot_path: ";
    rosidl_generator_traits::value_to_yaml(msg.snapshot_path, out);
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
  const ConfigurationSnapshot & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: snapshot_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "snapshot_id: ";
    rosidl_generator_traits::value_to_yaml(msg.snapshot_id, out);
    out << "\n";
  }

  // member: schema_version
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "schema_version: ";
    rosidl_generator_traits::value_to_yaml(msg.schema_version, out);
    out << "\n";
  }

  // member: software_version
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "software_version: ";
    rosidl_generator_traits::value_to_yaml(msg.software_version, out);
    out << "\n";
  }

  // member: git_commit
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "git_commit: ";
    rosidl_generator_traits::value_to_yaml(msg.git_commit, out);
    out << "\n";
  }

  // member: run_mode
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "run_mode: ";
    rosidl_generator_traits::value_to_yaml(msg.run_mode, out);
    out << "\n";
  }

  // member: profile_name
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "profile_name: ";
    rosidl_generator_traits::value_to_yaml(msg.profile_name, out);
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

  // member: configuration_checksum
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "configuration_checksum: ";
    rosidl_generator_traits::value_to_yaml(msg.configuration_checksum, out);
    out << "\n";
  }

  // member: snapshot_path
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "snapshot_path: ";
    rosidl_generator_traits::value_to_yaml(msg.snapshot_path, out);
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

inline std::string to_yaml(const ConfigurationSnapshot & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::ConfigurationSnapshot>()
{
  return "warehouse_robot_interfaces::msg::ConfigurationSnapshot";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::ConfigurationSnapshot>()
{
  return "warehouse_robot_interfaces/msg/ConfigurationSnapshot";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::ConfigurationSnapshot>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::ConfigurationSnapshot>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::ConfigurationSnapshot>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__TRAITS_HPP_
