// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/ClearTransportFault.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CLEAR_TRANSPORT_FAULT__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CLEAR_TRANSPORT_FAULT__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/clear_transport_fault__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{


}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ClearTransportFault_Request>()
{
  return ::warehouse_robot_interfaces::srv::ClearTransportFault_Request(rosidl_runtime_cpp::MessageInitialization::ZERO);
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ClearTransportFault_Response_message
{
public:
  explicit Init_ClearTransportFault_Response_message(::warehouse_robot_interfaces::srv::ClearTransportFault_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ClearTransportFault_Response message(::warehouse_robot_interfaces::srv::ClearTransportFault_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ClearTransportFault_Response msg_;
};

class Init_ClearTransportFault_Response_success
{
public:
  Init_ClearTransportFault_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ClearTransportFault_Response_message success(::warehouse_robot_interfaces::srv::ClearTransportFault_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_ClearTransportFault_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ClearTransportFault_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ClearTransportFault_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ClearTransportFault_Response_success();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CLEAR_TRANSPORT_FAULT__BUILDER_HPP_
