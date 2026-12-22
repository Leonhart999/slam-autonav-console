// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from warehouse_robot_interfaces:msg/MissionMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__TRAITS_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "warehouse_robot_interfaces/msg/detail/mission_metrics__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__traits.hpp"

namespace warehouse_robot_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const MissionMetrics & msg,
  std::ostream & out)
{
  out << "{";
  // member: mission_id
  {
    out << "mission_id: ";
    rosidl_generator_traits::value_to_yaml(msg.mission_id, out);
    out << ", ";
  }

  // member: final_state
  {
    out << "final_state: ";
    rosidl_generator_traits::value_to_yaml(msg.final_state, out);
    out << ", ";
  }

  // member: error_code
  {
    out << "error_code: ";
    rosidl_generator_traits::value_to_yaml(msg.error_code, out);
    out << ", ";
  }

  // member: duration_sec
  {
    out << "duration_sec: ";
    rosidl_generator_traits::value_to_yaml(msg.duration_sec, out);
    out << ", ";
  }

  // member: distance_m
  {
    out << "distance_m: ";
    rosidl_generator_traits::value_to_yaml(msg.distance_m, out);
    out << ", ";
  }

  // member: safety_event_count
  {
    out << "safety_event_count: ";
    rosidl_generator_traits::value_to_yaml(msg.safety_event_count, out);
    out << ", ";
  }

  // member: retry_count
  {
    out << "retry_count: ";
    rosidl_generator_traits::value_to_yaml(msg.retry_count, out);
    out << ", ";
  }

  // member: scenario_name
  {
    out << "scenario_name: ";
    rosidl_generator_traits::value_to_yaml(msg.scenario_name, out);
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

  // member: configuration_id
  {
    out << "configuration_id: ";
    rosidl_generator_traits::value_to_yaml(msg.configuration_id, out);
    out << ", ";
  }

  // member: configuration_checksum
  {
    out << "configuration_checksum: ";
    rosidl_generator_traits::value_to_yaml(msg.configuration_checksum, out);
    out << ", ";
  }

  // member: run_mode
  {
    out << "run_mode: ";
    rosidl_generator_traits::value_to_yaml(msg.run_mode, out);
    out << ", ";
  }

  // member: hardware_profile
  {
    out << "hardware_profile: ";
    rosidl_generator_traits::value_to_yaml(msg.hardware_profile, out);
    out << ", ";
  }

  // member: recovery_count
  {
    out << "recovery_count: ";
    rosidl_generator_traits::value_to_yaml(msg.recovery_count, out);
    out << ", ";
  }

  // member: fault_seed
  {
    out << "fault_seed: ";
    rosidl_generator_traits::value_to_yaml(msg.fault_seed, out);
    out << ", ";
  }

  // member: transport_dropped_count
  {
    out << "transport_dropped_count: ";
    rosidl_generator_traits::value_to_yaml(msg.transport_dropped_count, out);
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
  const MissionMetrics & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: mission_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "mission_id: ";
    rosidl_generator_traits::value_to_yaml(msg.mission_id, out);
    out << "\n";
  }

  // member: final_state
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "final_state: ";
    rosidl_generator_traits::value_to_yaml(msg.final_state, out);
    out << "\n";
  }

  // member: error_code
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "error_code: ";
    rosidl_generator_traits::value_to_yaml(msg.error_code, out);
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

  // member: distance_m
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "distance_m: ";
    rosidl_generator_traits::value_to_yaml(msg.distance_m, out);
    out << "\n";
  }

  // member: safety_event_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "safety_event_count: ";
    rosidl_generator_traits::value_to_yaml(msg.safety_event_count, out);
    out << "\n";
  }

  // member: retry_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "retry_count: ";
    rosidl_generator_traits::value_to_yaml(msg.retry_count, out);
    out << "\n";
  }

  // member: scenario_name
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "scenario_name: ";
    rosidl_generator_traits::value_to_yaml(msg.scenario_name, out);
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

  // member: configuration_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "configuration_id: ";
    rosidl_generator_traits::value_to_yaml(msg.configuration_id, out);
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

  // member: run_mode
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "run_mode: ";
    rosidl_generator_traits::value_to_yaml(msg.run_mode, out);
    out << "\n";
  }

  // member: hardware_profile
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "hardware_profile: ";
    rosidl_generator_traits::value_to_yaml(msg.hardware_profile, out);
    out << "\n";
  }

  // member: recovery_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "recovery_count: ";
    rosidl_generator_traits::value_to_yaml(msg.recovery_count, out);
    out << "\n";
  }

  // member: fault_seed
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "fault_seed: ";
    rosidl_generator_traits::value_to_yaml(msg.fault_seed, out);
    out << "\n";
  }

  // member: transport_dropped_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "transport_dropped_count: ";
    rosidl_generator_traits::value_to_yaml(msg.transport_dropped_count, out);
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

inline std::string to_yaml(const MissionMetrics & msg, bool use_flow_style = false)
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
  const warehouse_robot_interfaces::msg::MissionMetrics & msg,
  std::ostream & out, size_t indentation = 0)
{
  warehouse_robot_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use warehouse_robot_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const warehouse_robot_interfaces::msg::MissionMetrics & msg)
{
  return warehouse_robot_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<warehouse_robot_interfaces::msg::MissionMetrics>()
{
  return "warehouse_robot_interfaces::msg::MissionMetrics";
}

template<>
inline const char * name<warehouse_robot_interfaces::msg::MissionMetrics>()
{
  return "warehouse_robot_interfaces/msg/MissionMetrics";
}

template<>
struct has_fixed_size<warehouse_robot_interfaces::msg::MissionMetrics>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<warehouse_robot_interfaces::msg::MissionMetrics>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<warehouse_robot_interfaces::msg::MissionMetrics>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__TRAITS_HPP_
