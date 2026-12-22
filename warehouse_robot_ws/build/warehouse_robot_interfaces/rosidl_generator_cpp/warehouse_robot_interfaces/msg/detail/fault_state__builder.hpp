// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/FaultState.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/fault_state__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_FaultState_active
{
public:
  explicit Init_FaultState_active(::warehouse_robot_interfaces::msg::FaultState & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::FaultState active(::warehouse_robot_interfaces::msg::FaultState::_active_type arg)
  {
    msg_.active = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::FaultState msg_;
};

class Init_FaultState_value
{
public:
  explicit Init_FaultState_value(::warehouse_robot_interfaces::msg::FaultState & msg)
  : msg_(msg)
  {}
  Init_FaultState_active value(::warehouse_robot_interfaces::msg::FaultState::_value_type arg)
  {
    msg_.value = std::move(arg);
    return Init_FaultState_active(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::FaultState msg_;
};

class Init_FaultState_fault_type
{
public:
  Init_FaultState_fault_type()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_FaultState_value fault_type(::warehouse_robot_interfaces::msg::FaultState::_fault_type_type arg)
  {
    msg_.fault_type = std::move(arg);
    return Init_FaultState_value(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::FaultState msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::FaultState>()
{
  return warehouse_robot_interfaces::msg::builder::Init_FaultState_fault_type();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__BUILDER_HPP_
