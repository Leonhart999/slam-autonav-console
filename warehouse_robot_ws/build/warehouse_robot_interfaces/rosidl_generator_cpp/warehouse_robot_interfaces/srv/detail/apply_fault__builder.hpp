// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/ApplyFault.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_FAULT__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_FAULT__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/apply_fault__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ApplyFault_Request_duration_sec
{
public:
  explicit Init_ApplyFault_Request_duration_sec(::warehouse_robot_interfaces::srv::ApplyFault_Request & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ApplyFault_Request duration_sec(::warehouse_robot_interfaces::srv::ApplyFault_Request::_duration_sec_type arg)
  {
    msg_.duration_sec = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyFault_Request msg_;
};

class Init_ApplyFault_Request_value
{
public:
  explicit Init_ApplyFault_Request_value(::warehouse_robot_interfaces::srv::ApplyFault_Request & msg)
  : msg_(msg)
  {}
  Init_ApplyFault_Request_duration_sec value(::warehouse_robot_interfaces::srv::ApplyFault_Request::_value_type arg)
  {
    msg_.value = std::move(arg);
    return Init_ApplyFault_Request_duration_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyFault_Request msg_;
};

class Init_ApplyFault_Request_fault_type
{
public:
  Init_ApplyFault_Request_fault_type()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ApplyFault_Request_value fault_type(::warehouse_robot_interfaces::srv::ApplyFault_Request::_fault_type_type arg)
  {
    msg_.fault_type = std::move(arg);
    return Init_ApplyFault_Request_value(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyFault_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ApplyFault_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ApplyFault_Request_fault_type();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ApplyFault_Response_message
{
public:
  explicit Init_ApplyFault_Response_message(::warehouse_robot_interfaces::srv::ApplyFault_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ApplyFault_Response message(::warehouse_robot_interfaces::srv::ApplyFault_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyFault_Response msg_;
};

class Init_ApplyFault_Response_accepted
{
public:
  Init_ApplyFault_Response_accepted()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ApplyFault_Response_message accepted(::warehouse_robot_interfaces::srv::ApplyFault_Response::_accepted_type arg)
  {
    msg_.accepted = std::move(arg);
    return Init_ApplyFault_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyFault_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ApplyFault_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ApplyFault_Response_accepted();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_FAULT__BUILDER_HPP_
