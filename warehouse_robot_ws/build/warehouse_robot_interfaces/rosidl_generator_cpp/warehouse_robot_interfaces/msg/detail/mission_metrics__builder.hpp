// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/MissionMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/mission_metrics__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_MissionMetrics_stamp
{
public:
  explicit Init_MissionMetrics_stamp(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::MissionMetrics stamp(::warehouse_robot_interfaces::msg::MissionMetrics::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_transport_dropped_count
{
public:
  explicit Init_MissionMetrics_transport_dropped_count(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_stamp transport_dropped_count(::warehouse_robot_interfaces::msg::MissionMetrics::_transport_dropped_count_type arg)
  {
    msg_.transport_dropped_count = std::move(arg);
    return Init_MissionMetrics_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_fault_seed
{
public:
  explicit Init_MissionMetrics_fault_seed(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_transport_dropped_count fault_seed(::warehouse_robot_interfaces::msg::MissionMetrics::_fault_seed_type arg)
  {
    msg_.fault_seed = std::move(arg);
    return Init_MissionMetrics_transport_dropped_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_recovery_count
{
public:
  explicit Init_MissionMetrics_recovery_count(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_fault_seed recovery_count(::warehouse_robot_interfaces::msg::MissionMetrics::_recovery_count_type arg)
  {
    msg_.recovery_count = std::move(arg);
    return Init_MissionMetrics_fault_seed(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_hardware_profile
{
public:
  explicit Init_MissionMetrics_hardware_profile(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_recovery_count hardware_profile(::warehouse_robot_interfaces::msg::MissionMetrics::_hardware_profile_type arg)
  {
    msg_.hardware_profile = std::move(arg);
    return Init_MissionMetrics_recovery_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_run_mode
{
public:
  explicit Init_MissionMetrics_run_mode(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_hardware_profile run_mode(::warehouse_robot_interfaces::msg::MissionMetrics::_run_mode_type arg)
  {
    msg_.run_mode = std::move(arg);
    return Init_MissionMetrics_hardware_profile(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_configuration_checksum
{
public:
  explicit Init_MissionMetrics_configuration_checksum(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_run_mode configuration_checksum(::warehouse_robot_interfaces::msg::MissionMetrics::_configuration_checksum_type arg)
  {
    msg_.configuration_checksum = std::move(arg);
    return Init_MissionMetrics_run_mode(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_configuration_id
{
public:
  explicit Init_MissionMetrics_configuration_id(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_configuration_checksum configuration_id(::warehouse_robot_interfaces::msg::MissionMetrics::_configuration_id_type arg)
  {
    msg_.configuration_id = std::move(arg);
    return Init_MissionMetrics_configuration_checksum(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_map_checksum
{
public:
  explicit Init_MissionMetrics_map_checksum(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_configuration_id map_checksum(::warehouse_robot_interfaces::msg::MissionMetrics::_map_checksum_type arg)
  {
    msg_.map_checksum = std::move(arg);
    return Init_MissionMetrics_configuration_id(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_map_id
{
public:
  explicit Init_MissionMetrics_map_id(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_map_checksum map_id(::warehouse_robot_interfaces::msg::MissionMetrics::_map_id_type arg)
  {
    msg_.map_id = std::move(arg);
    return Init_MissionMetrics_map_checksum(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_scenario_name
{
public:
  explicit Init_MissionMetrics_scenario_name(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_map_id scenario_name(::warehouse_robot_interfaces::msg::MissionMetrics::_scenario_name_type arg)
  {
    msg_.scenario_name = std::move(arg);
    return Init_MissionMetrics_map_id(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_retry_count
{
public:
  explicit Init_MissionMetrics_retry_count(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_scenario_name retry_count(::warehouse_robot_interfaces::msg::MissionMetrics::_retry_count_type arg)
  {
    msg_.retry_count = std::move(arg);
    return Init_MissionMetrics_scenario_name(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_safety_event_count
{
public:
  explicit Init_MissionMetrics_safety_event_count(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_retry_count safety_event_count(::warehouse_robot_interfaces::msg::MissionMetrics::_safety_event_count_type arg)
  {
    msg_.safety_event_count = std::move(arg);
    return Init_MissionMetrics_retry_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_distance_m
{
public:
  explicit Init_MissionMetrics_distance_m(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_safety_event_count distance_m(::warehouse_robot_interfaces::msg::MissionMetrics::_distance_m_type arg)
  {
    msg_.distance_m = std::move(arg);
    return Init_MissionMetrics_safety_event_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_duration_sec
{
public:
  explicit Init_MissionMetrics_duration_sec(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_distance_m duration_sec(::warehouse_robot_interfaces::msg::MissionMetrics::_duration_sec_type arg)
  {
    msg_.duration_sec = std::move(arg);
    return Init_MissionMetrics_distance_m(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_error_code
{
public:
  explicit Init_MissionMetrics_error_code(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_duration_sec error_code(::warehouse_robot_interfaces::msg::MissionMetrics::_error_code_type arg)
  {
    msg_.error_code = std::move(arg);
    return Init_MissionMetrics_duration_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_final_state
{
public:
  explicit Init_MissionMetrics_final_state(::warehouse_robot_interfaces::msg::MissionMetrics & msg)
  : msg_(msg)
  {}
  Init_MissionMetrics_error_code final_state(::warehouse_robot_interfaces::msg::MissionMetrics::_final_state_type arg)
  {
    msg_.final_state = std::move(arg);
    return Init_MissionMetrics_error_code(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

class Init_MissionMetrics_mission_id
{
public:
  Init_MissionMetrics_mission_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_MissionMetrics_final_state mission_id(::warehouse_robot_interfaces::msg::MissionMetrics::_mission_id_type arg)
  {
    msg_.mission_id = std::move(arg);
    return Init_MissionMetrics_final_state(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionMetrics msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::MissionMetrics>()
{
  return warehouse_robot_interfaces::msg::builder::Init_MissionMetrics_mission_id();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__BUILDER_HPP_
