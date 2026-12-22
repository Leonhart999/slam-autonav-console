// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/HardwareStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__HARDWARE_STATUS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__HARDWARE_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/hardware_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_HardwareStatus_stamp
{
public:
  explicit Init_HardwareStatus_stamp(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::HardwareStatus stamp(::warehouse_robot_interfaces::msg::HardwareStatus::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_error_message
{
public:
  explicit Init_HardwareStatus_error_message(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  Init_HardwareStatus_stamp error_message(::warehouse_robot_interfaces::msg::HardwareStatus::_error_message_type arg)
  {
    msg_.error_message = std::move(arg);
    return Init_HardwareStatus_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_error_code
{
public:
  explicit Init_HardwareStatus_error_code(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  Init_HardwareStatus_error_message error_code(::warehouse_robot_interfaces::msg::HardwareStatus::_error_code_type arg)
  {
    msg_.error_code = std::move(arg);
    return Init_HardwareStatus_error_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_missing_requirements
{
public:
  explicit Init_HardwareStatus_missing_requirements(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  Init_HardwareStatus_error_code missing_requirements(::warehouse_robot_interfaces::msg::HardwareStatus::_missing_requirements_type arg)
  {
    msg_.missing_requirements = std::move(arg);
    return Init_HardwareStatus_error_code(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_capabilities
{
public:
  explicit Init_HardwareStatus_capabilities(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  Init_HardwareStatus_missing_requirements capabilities(::warehouse_robot_interfaces::msg::HardwareStatus::_capabilities_type arg)
  {
    msg_.capabilities = std::move(arg);
    return Init_HardwareStatus_missing_requirements(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_ready
{
public:
  explicit Init_HardwareStatus_ready(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  Init_HardwareStatus_capabilities ready(::warehouse_robot_interfaces::msg::HardwareStatus::_ready_type arg)
  {
    msg_.ready = std::move(arg);
    return Init_HardwareStatus_capabilities(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_profile_name
{
public:
  explicit Init_HardwareStatus_profile_name(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  Init_HardwareStatus_ready profile_name(::warehouse_robot_interfaces::msg::HardwareStatus::_profile_name_type arg)
  {
    msg_.profile_name = std::move(arg);
    return Init_HardwareStatus_ready(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_mode_label
{
public:
  explicit Init_HardwareStatus_mode_label(::warehouse_robot_interfaces::msg::HardwareStatus & msg)
  : msg_(msg)
  {}
  Init_HardwareStatus_profile_name mode_label(::warehouse_robot_interfaces::msg::HardwareStatus::_mode_label_type arg)
  {
    msg_.mode_label = std::move(arg);
    return Init_HardwareStatus_profile_name(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

class Init_HardwareStatus_mode
{
public:
  Init_HardwareStatus_mode()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_HardwareStatus_mode_label mode(::warehouse_robot_interfaces::msg::HardwareStatus::_mode_type arg)
  {
    msg_.mode = std::move(arg);
    return Init_HardwareStatus_mode_label(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::HardwareStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::HardwareStatus>()
{
  return warehouse_robot_interfaces::msg::builder::Init_HardwareStatus_mode();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__HARDWARE_STATUS__BUILDER_HPP_
