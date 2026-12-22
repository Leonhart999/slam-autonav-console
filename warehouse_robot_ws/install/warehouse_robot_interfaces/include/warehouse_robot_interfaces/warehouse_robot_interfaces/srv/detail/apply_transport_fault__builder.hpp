// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/ApplyTransportFault.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_TRANSPORT_FAULT__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_TRANSPORT_FAULT__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/apply_transport_fault__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ApplyTransportFault_Request_seed
{
public:
  explicit Init_ApplyTransportFault_Request_seed(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Request seed(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request::_seed_type arg)
  {
    msg_.seed = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Request msg_;
};

class Init_ApplyTransportFault_Request_duration_sec
{
public:
  explicit Init_ApplyTransportFault_Request_duration_sec(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request & msg)
  : msg_(msg)
  {}
  Init_ApplyTransportFault_Request_seed duration_sec(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request::_duration_sec_type arg)
  {
    msg_.duration_sec = std::move(arg);
    return Init_ApplyTransportFault_Request_seed(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Request msg_;
};

class Init_ApplyTransportFault_Request_value
{
public:
  explicit Init_ApplyTransportFault_Request_value(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request & msg)
  : msg_(msg)
  {}
  Init_ApplyTransportFault_Request_duration_sec value(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request::_value_type arg)
  {
    msg_.value = std::move(arg);
    return Init_ApplyTransportFault_Request_duration_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Request msg_;
};

class Init_ApplyTransportFault_Request_fault_type
{
public:
  explicit Init_ApplyTransportFault_Request_fault_type(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request & msg)
  : msg_(msg)
  {}
  Init_ApplyTransportFault_Request_value fault_type(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request::_fault_type_type arg)
  {
    msg_.fault_type = std::move(arg);
    return Init_ApplyTransportFault_Request_value(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Request msg_;
};

class Init_ApplyTransportFault_Request_target
{
public:
  Init_ApplyTransportFault_Request_target()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ApplyTransportFault_Request_fault_type target(::warehouse_robot_interfaces::srv::ApplyTransportFault_Request::_target_type arg)
  {
    msg_.target = std::move(arg);
    return Init_ApplyTransportFault_Request_fault_type(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ApplyTransportFault_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ApplyTransportFault_Request_target();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ApplyTransportFault_Response_message
{
public:
  explicit Init_ApplyTransportFault_Response_message(::warehouse_robot_interfaces::srv::ApplyTransportFault_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Response message(::warehouse_robot_interfaces::srv::ApplyTransportFault_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Response msg_;
};

class Init_ApplyTransportFault_Response_accepted
{
public:
  Init_ApplyTransportFault_Response_accepted()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ApplyTransportFault_Response_message accepted(::warehouse_robot_interfaces::srv::ApplyTransportFault_Response::_accepted_type arg)
  {
    msg_.accepted = std::move(arg);
    return Init_ApplyTransportFault_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ApplyTransportFault_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ApplyTransportFault_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ApplyTransportFault_Response_accepted();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_TRANSPORT_FAULT__BUILDER_HPP_
