// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:srv/CaptureConfiguration.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/srv/detail/capture_configuration__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace warehouse_robot_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const CaptureConfiguration_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: reason
  {
    out << "reason: ";
    rosidl_generator_traits::value_to_yaml(msg.reason, out);
    out << ", ";
  }

  // member: output_dir
  {
    out << "output_dir: ";
    rosidl_generator_traits::value_to_yaml(msg.output_dir, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const CaptureConfiguration_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: reason
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "reason: ";
    rosidl_generator_traits::value_to_yaml(msg.reason, out);
    out << "\n";
  }

  // member: output_dir
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "output_dir: ";
    rosidl_generator_traits::value_to_yaml(msg.output_dir, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const CaptureConfiguration_Request & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::srv::CaptureConfiguration_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::srv::CaptureConfiguration_Request & msg)
{
  return warehouse_robot_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>()
{
  return "warehouse_robot_interfaces::srv::CaptureConfiguration_Request";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>()
{
  return "warehouse_robot_interfaces/srv/CaptureConfiguration_Request";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace warehouse_robot_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const CaptureConfiguration_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: success
  {
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
    out << ", ";
  }

  // member: snapshot_id
  {
    out << "snapshot_id: ";
    rosidl_generator_traits::value_to_yaml(msg.snapshot_id, out);
    out << ", ";
  }

  // member: snapshot_path
  {
    out << "snapshot_path: ";
    rosidl_generator_traits::value_to_yaml(msg.snapshot_path, out);
    out << ", ";
  }

  // member: configuration_checksum
  {
    out << "configuration_checksum: ";
    rosidl_generator_traits::value_to_yaml(msg.configuration_checksum, out);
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
  const CaptureConfiguration_Response & msg,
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

  // member: snapshot_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "snapshot_id: ";
    rosidl_generator_traits::value_to_yaml(msg.snapshot_id, out);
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

  // member: configuration_checksum
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "configuration_checksum: ";
    rosidl_generator_traits::value_to_yaml(msg.configuration_checksum, out);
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

inline std::string to_yaml(const CaptureConfiguration_Response & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace warehouse_robot_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use warehouse_robot_interfaces::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const warehouse_robot_interfaces::srv::CaptureConfiguration_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::srv::CaptureConfiguration_Response & msg)
{
  return warehouse_robot_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>()
{
  return "warehouse_robot_interfaces::srv::CaptureConfiguration_Response";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>()
{
  return "warehouse_robot_interfaces/srv/CaptureConfiguration_Response";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::CaptureConfiguration>()
{
  return "warehouse_robot_interfaces::srv::CaptureConfiguration";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::CaptureConfiguration>()
{
  return "warehouse_robot_interfaces/srv/CaptureConfiguration";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::CaptureConfiguration>
  : std::integral_constant<
    bool,
    has_fixed_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>::value &&
    has_fixed_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>::value
  >
{
};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::CaptureConfiguration>
  : std::integral_constant<
    bool,
    has_bounded_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>::value &&
    has_bounded_size<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>::value
  >
{
};

template<>
struct is_service<warehouse_robot_interfaces::srv::CaptureConfiguration>
  : std::true_type
{
};

template<>
struct is_service_request<warehouse_robot_interfaces::srv::CaptureConfiguration_Request>
  : std::true_type
{
};

template<>
struct is_service_response<warehouse_robot_interfaces::srv::CaptureConfiguration_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__TRAITS_HPP_
