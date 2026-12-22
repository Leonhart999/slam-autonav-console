// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/SystemMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/system_metrics__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_SystemMetrics_stamp
{
public:
  explicit Init_SystemMetrics_stamp(::warehouse_robot_interfaces::msg::SystemMetrics & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::SystemMetrics stamp(::warehouse_robot_interfaces::msg::SystemMetrics::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SystemMetrics msg_;
};

class Init_SystemMetrics_publish_frequency_hz
{
public:
  explicit Init_SystemMetrics_publish_frequency_hz(::warehouse_robot_interfaces::msg::SystemMetrics & msg)
  : msg_(msg)
  {}
  Init_SystemMetrics_stamp publish_frequency_hz(::warehouse_robot_interfaces::msg::SystemMetrics::_publish_frequency_hz_type arg)
  {
    msg_.publish_frequency_hz = std::move(arg);
    return Init_SystemMetrics_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SystemMetrics msg_;
};

class Init_SystemMetrics_resident_memory_mib
{
public:
  explicit Init_SystemMetrics_resident_memory_mib(::warehouse_robot_interfaces::msg::SystemMetrics & msg)
  : msg_(msg)
  {}
  Init_SystemMetrics_publish_frequency_hz resident_memory_mib(::warehouse_robot_interfaces::msg::SystemMetrics::_resident_memory_mib_type arg)
  {
    msg_.resident_memory_mib = std::move(arg);
    return Init_SystemMetrics_publish_frequency_hz(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SystemMetrics msg_;
};

class Init_SystemMetrics_process_cpu_sec
{
public:
  explicit Init_SystemMetrics_process_cpu_sec(::warehouse_robot_interfaces::msg::SystemMetrics & msg)
  : msg_(msg)
  {}
  Init_SystemMetrics_resident_memory_mib process_cpu_sec(::warehouse_robot_interfaces::msg::SystemMetrics::_process_cpu_sec_type arg)
  {
    msg_.process_cpu_sec = std::move(arg);
    return Init_SystemMetrics_resident_memory_mib(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SystemMetrics msg_;
};

class Init_SystemMetrics_node_name
{
public:
  Init_SystemMetrics_node_name()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_SystemMetrics_process_cpu_sec node_name(::warehouse_robot_interfaces::msg::SystemMetrics::_node_name_type arg)
  {
    msg_.node_name = std::move(arg);
    return Init_SystemMetrics_process_cpu_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SystemMetrics msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::SystemMetrics>()
{
  return warehouse_robot_interfaces::msg::builder::Init_SystemMetrics_node_name();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__BUILDER_HPP_
