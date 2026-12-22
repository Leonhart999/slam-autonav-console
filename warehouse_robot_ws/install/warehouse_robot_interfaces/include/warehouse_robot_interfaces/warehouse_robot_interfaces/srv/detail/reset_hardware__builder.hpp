// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/ResetHardware.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_HARDWARE__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_HARDWARE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/reset_hardware__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ResetHardware_Request_clear_health_history
{
public:
  Init_ResetHardware_Request_clear_health_history()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::warehouse_robot_interfaces::srv::ResetHardware_Request clear_health_history(::warehouse_robot_interfaces::srv::ResetHardware_Request::_clear_health_history_type arg)
  {
    msg_.clear_health_history = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ResetHardware_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ResetHardware_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ResetHardware_Request_clear_health_history();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ResetHardware_Response_message
{
public:
  explicit Init_ResetHardware_Response_message(::warehouse_robot_interfaces::srv::ResetHardware_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ResetHardware_Response message(::warehouse_robot_interfaces::srv::ResetHardware_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ResetHardware_Response msg_;
};

class Init_ResetHardware_Response_success
{
public:
  Init_ResetHardware_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ResetHardware_Response_message success(::warehouse_robot_interfaces::srv::ResetHardware_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_ResetHardware_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ResetHardware_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ResetHardware_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ResetHardware_Response_success();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_HARDWARE__BUILDER_HPP_
