// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/SafetyStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/safety_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_SafetyStatus_stamp
{
public:
  explicit Init_SafetyStatus_stamp(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::SafetyStatus stamp(::warehouse_robot_interfaces::msg::SafetyStatus::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_localization_age_sec
{
public:
  explicit Init_SafetyStatus_localization_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_stamp localization_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus::_localization_age_sec_type arg)
  {
    msg_.localization_age_sec = std::move(arg);
    return Init_SafetyStatus_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_battery_age_sec
{
public:
  explicit Init_SafetyStatus_battery_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_localization_age_sec battery_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus::_battery_age_sec_type arg)
  {
    msg_.battery_age_sec = std::move(arg);
    return Init_SafetyStatus_localization_age_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_odom_age_sec
{
public:
  explicit Init_SafetyStatus_odom_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_battery_age_sec odom_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus::_odom_age_sec_type arg)
  {
    msg_.odom_age_sec = std::move(arg);
    return Init_SafetyStatus_battery_age_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_scan_age_sec
{
public:
  explicit Init_SafetyStatus_scan_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_odom_age_sec scan_age_sec(::warehouse_robot_interfaces::msg::SafetyStatus::_scan_age_sec_type arg)
  {
    msg_.scan_age_sec = std::move(arg);
    return Init_SafetyStatus_odom_age_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_localization_required
{
public:
  explicit Init_SafetyStatus_localization_required(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_scan_age_sec localization_required(::warehouse_robot_interfaces::msg::SafetyStatus::_localization_required_type arg)
  {
    msg_.localization_required = std::move(arg);
    return Init_SafetyStatus_scan_age_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_bumper_pressed
{
public:
  explicit Init_SafetyStatus_bumper_pressed(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_localization_required bumper_pressed(::warehouse_robot_interfaces::msg::SafetyStatus::_bumper_pressed_type arg)
  {
    msg_.bumper_pressed = std::move(arg);
    return Init_SafetyStatus_localization_required(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_emergency_stop
{
public:
  explicit Init_SafetyStatus_emergency_stop(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_bumper_pressed emergency_stop(::warehouse_robot_interfaces::msg::SafetyStatus::_emergency_stop_type arg)
  {
    msg_.emergency_stop = std::move(arg);
    return Init_SafetyStatus_bumper_pressed(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_reason
{
public:
  explicit Init_SafetyStatus_reason(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_emergency_stop reason(::warehouse_robot_interfaces::msg::SafetyStatus::_reason_type arg)
  {
    msg_.reason = std::move(arg);
    return Init_SafetyStatus_emergency_stop(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_latched
{
public:
  explicit Init_SafetyStatus_latched(::warehouse_robot_interfaces::msg::SafetyStatus & msg)
  : msg_(msg)
  {}
  Init_SafetyStatus_reason latched(::warehouse_robot_interfaces::msg::SafetyStatus::_latched_type arg)
  {
    msg_.latched = std::move(arg);
    return Init_SafetyStatus_reason(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

class Init_SafetyStatus_command_allowed
{
public:
  Init_SafetyStatus_command_allowed()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_SafetyStatus_latched command_allowed(::warehouse_robot_interfaces::msg::SafetyStatus::_command_allowed_type arg)
  {
    msg_.command_allowed = std::move(arg);
    return Init_SafetyStatus_latched(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::SafetyStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::SafetyStatus>()
{
  return warehouse_robot_interfaces::msg::builder::Init_SafetyStatus_command_allowed();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__BUILDER_HPP_
