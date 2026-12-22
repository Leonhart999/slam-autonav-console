// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:srv/ClearTransportFault.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CLEAR_TRANSPORT_FAULT__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CLEAR_TRANSPORT_FAULT__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/srv/detail/clear_transport_fault__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace warehouse_robot_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const ClearTransportFault_Request & msg,
  std::ostream & out)
{
  (void)msg;
  out << "null";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ClearTransportFault_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  (void)msg;
  (void)indentation;
  out << "null\n";
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ClearTransportFault_Request & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::srv::ClearTransportFault_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::srv::ClearTransportFault_Request & msg)
{
  return warehouse_robot_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::ClearTransportFault_Request>()
{
  return "warehouse_robot_interfaces::srv::ClearTransportFault_Request";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::ClearTransportFault_Request>()
{
  return "warehouse_robot_interfaces/srv/ClearTransportFault_Request";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::ClearTransportFault_Request>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::ClearTransportFault_Request>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<warehouse_robot_interfaces::srv::ClearTransportFault_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace warehouse_robot_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const ClearTransportFault_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: success
  {
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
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
  const ClearTransportFault_Response & msg,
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

inline std::string to_yaml(const ClearTransportFault_Response & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::srv::ClearTransportFault_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::srv::ClearTransportFault_Response & msg)
{
  return warehouse_robot_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::ClearTransportFault_Response>()
{
  return "warehouse_robot_interfaces::srv::ClearTransportFault_Response";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::ClearTransportFault_Response>()
{
  return "warehouse_robot_interfaces/srv/ClearTransportFault_Response";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::ClearTransportFault_Response>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::ClearTransportFault_Response>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::srv::ClearTransportFault_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::ClearTransportFault>()
{
  return "warehouse_robot_interfaces::srv::ClearTransportFault";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::ClearTransportFault>()
{
  return "warehouse_robot_interfaces/srv/ClearTransportFault";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::ClearTransportFault>
  : std::integral_constant<
    bool,
    has_fixed_size<warehouse_robot_interfaces::srv::ClearTransportFault_Request>::value &&
    has_fixed_size<warehouse_robot_interfaces::srv::ClearTransportFault_Response>::value
  >
{
};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::ClearTransportFault>
  : std::integral_constant<
    bool,
    has_bounded_size<warehouse_robot_interfaces::srv::ClearTransportFault_Request>::value &&
    has_bounded_size<warehouse_robot_interfaces::srv::ClearTransportFault_Response>::value
  >
{
};

template<>
struct is_service<warehouse_robot_interfaces::srv::ClearTransportFault>
  : std::true_type
{
};

template<>
struct is_service_request<warehouse_robot_interfaces::srv::ClearTransportFault_Request>
  : std::true_type
{
};

template<>
struct is_service_response<warehouse_robot_interfaces::srv::ClearTransportFault_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CLEAR_TRANSPORT_FAULT__TRAITS_HPP_
