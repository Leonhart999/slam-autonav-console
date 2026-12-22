// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/RecoveryStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/recovery_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_RecoveryStatus_stamp
{
public:
  explicit Init_RecoveryStatus_stamp(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::RecoveryStatus stamp(::warehouse_robot_interfaces::msg::RecoveryStatus::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_reason
{
public:
  explicit Init_RecoveryStatus_reason(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_stamp reason(::warehouse_robot_interfaces::msg::RecoveryStatus::_reason_type arg)
  {
    msg_.reason = std::move(arg);
    return Init_RecoveryStatus_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_trigger_error_code
{
public:
  explicit Init_RecoveryStatus_trigger_error_code(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_reason trigger_error_code(::warehouse_robot_interfaces::msg::RecoveryStatus::_trigger_error_code_type arg)
  {
    msg_.trigger_error_code = std::move(arg);
    return Init_RecoveryStatus_reason(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_maximum_attempts
{
public:
  explicit Init_RecoveryStatus_maximum_attempts(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_trigger_error_code maximum_attempts(::warehouse_robot_interfaces::msg::RecoveryStatus::_maximum_attempts_type arg)
  {
    msg_.maximum_attempts = std::move(arg);
    return Init_RecoveryStatus_trigger_error_code(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_attempt
{
public:
  explicit Init_RecoveryStatus_attempt(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_maximum_attempts attempt(::warehouse_robot_interfaces::msg::RecoveryStatus::_attempt_type arg)
  {
    msg_.attempt = std::move(arg);
    return Init_RecoveryStatus_maximum_attempts(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_strategy
{
public:
  explicit Init_RecoveryStatus_strategy(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_attempt strategy(::warehouse_robot_interfaces::msg::RecoveryStatus::_strategy_type arg)
  {
    msg_.strategy = std::move(arg);
    return Init_RecoveryStatus_attempt(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_stage
{
public:
  explicit Init_RecoveryStatus_stage(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_strategy stage(::warehouse_robot_interfaces::msg::RecoveryStatus::_stage_type arg)
  {
    msg_.stage = std::move(arg);
    return Init_RecoveryStatus_strategy(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_mission_id
{
public:
  explicit Init_RecoveryStatus_mission_id(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_stage mission_id(::warehouse_robot_interfaces::msg::RecoveryStatus::_mission_id_type arg)
  {
    msg_.mission_id = std::move(arg);
    return Init_RecoveryStatus_stage(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_state_label
{
public:
  explicit Init_RecoveryStatus_state_label(::warehouse_robot_interfaces::msg::RecoveryStatus & msg)
  : msg_(msg)
  {}
  Init_RecoveryStatus_mission_id state_label(::warehouse_robot_interfaces::msg::RecoveryStatus::_state_label_type arg)
  {
    msg_.state_label = std::move(arg);
    return Init_RecoveryStatus_mission_id(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

class Init_RecoveryStatus_state
{
public:
  Init_RecoveryStatus_state()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RecoveryStatus_state_label state(::warehouse_robot_interfaces::msg::RecoveryStatus::_state_type arg)
  {
    msg_.state = std::move(arg);
    return Init_RecoveryStatus_state_label(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::RecoveryStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::RecoveryStatus>()
{
  return warehouse_robot_interfaces::msg::builder::Init_RecoveryStatus_state();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__RECOVERY_STATUS__BUILDER_HPP_
