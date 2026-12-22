// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:srv/ControlTraining.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/srv/detail/control_training__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace warehouse_robot_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const ControlTraining_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: experiment_id
  {
    out << "experiment_id: ";
    rosidl_generator_traits::value_to_yaml(msg.experiment_id, out);
    out << ", ";
  }

  // member: command
  {
    out << "command: ";
    rosidl_generator_traits::value_to_yaml(msg.command, out);
    out << ", ";
  }

  // member: student_id
  {
    out << "student_id: ";
    rosidl_generator_traits::value_to_yaml(msg.student_id, out);
    out << ", ";
  }

  // member: class_batch
  {
    out << "class_batch: ";
    rosidl_generator_traits::value_to_yaml(msg.class_batch, out);
    out << ", ";
  }

  // member: evidence_json
  {
    out << "evidence_json: ";
    rosidl_generator_traits::value_to_yaml(msg.evidence_json, out);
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
  const ControlTraining_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: experiment_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "experiment_id: ";
    rosidl_generator_traits::value_to_yaml(msg.experiment_id, out);
    out << "\n";
  }

  // member: command
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "command: ";
    rosidl_generator_traits::value_to_yaml(msg.command, out);
    out << "\n";
  }

  // member: student_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "student_id: ";
    rosidl_generator_traits::value_to_yaml(msg.student_id, out);
    out << "\n";
  }

  // member: class_batch
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "class_batch: ";
    rosidl_generator_traits::value_to_yaml(msg.class_batch, out);
    out << "\n";
  }

  // member: evidence_json
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "evidence_json: ";
    rosidl_generator_traits::value_to_yaml(msg.evidence_json, out);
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

inline std::string to_yaml(const ControlTraining_Request & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::srv::ControlTraining_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::srv::ControlTraining_Request & msg)
{
  return warehouse_robot_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::ControlTraining_Request>()
{
  return "warehouse_robot_interfaces::srv::ControlTraining_Request";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::ControlTraining_Request>()
{
  return "warehouse_robot_interfaces/srv/ControlTraining_Request";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::ControlTraining_Request>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::ControlTraining_Request>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::srv::ControlTraining_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace warehouse_robot_interfaces
{

namespace srv
{

inline void to_flow_style_yaml(
  const ControlTraining_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: accepted
  {
    out << "accepted: ";
    rosidl_generator_traits::value_to_yaml(msg.accepted, out);
    out << ", ";
  }

  // member: state
  {
    out << "state: ";
    rosidl_generator_traits::value_to_yaml(msg.state, out);
    out << ", ";
  }

  // member: score
  {
    out << "score: ";
    rosidl_generator_traits::value_to_yaml(msg.score, out);
    out << ", ";
  }

  // member: result_path
  {
    out << "result_path: ";
    rosidl_generator_traits::value_to_yaml(msg.result_path, out);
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
  const ControlTraining_Response & msg,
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

  // member: state
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "state: ";
    rosidl_generator_traits::value_to_yaml(msg.state, out);
    out << "\n";
  }

  // member: score
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "score: ";
    rosidl_generator_traits::value_to_yaml(msg.score, out);
    out << "\n";
  }

  // member: result_path
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "result_path: ";
    rosidl_generator_traits::value_to_yaml(msg.result_path, out);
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

inline std::string to_yaml(const ControlTraining_Response & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::srv::ControlTraining_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::srv::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::srv::ControlTraining_Response & msg)
{
  return warehouse_robot_interfaces::srv::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::ControlTraining_Response>()
{
  return "warehouse_robot_interfaces::srv::ControlTraining_Response";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::ControlTraining_Response>()
{
  return "warehouse_robot_interfaces/srv/ControlTraining_Response";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::ControlTraining_Response>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::ControlTraining_Response>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::srv::ControlTraining_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<warehouse_robot_interfaces::srv::ControlTraining>()
{
  return "warehouse_robot_interfaces::srv::ControlTraining";
}

template<>
inline const char * name<warehouse_robot_interfaces::srv::ControlTraining>()
{
  return "warehouse_robot_interfaces/srv/ControlTraining";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::srv::ControlTraining>
  : std::integral_constant<
    bool,
    has_fixed_size<warehouse_robot_interfaces::srv::ControlTraining_Request>::value &&
    has_fixed_size<warehouse_robot_interfaces::srv::ControlTraining_Response>::value
  >
{
};

template<>
struct has_bounded_size<warehouse_robot_interfaces::srv::ControlTraining>
  : std::integral_constant<
    bool,
    has_bounded_size<warehouse_robot_interfaces::srv::ControlTraining_Request>::value &&
    has_bounded_size<warehouse_robot_interfaces::srv::ControlTraining_Response>::value
  >
{
};

template<>
struct is_service<warehouse_robot_interfaces::srv::ControlTraining>
  : std::true_type
{
};

template<>
struct is_service_request<warehouse_robot_interfaces::srv::ControlTraining_Request>
  : std::true_type
{
};

template<>
struct is_service_response<warehouse_robot_interfaces::srv::ControlTraining_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__TRAITS_HPP_
