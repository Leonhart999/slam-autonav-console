// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/TrainingStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/training_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_TrainingStatus_stamp
{
public:
  explicit Init_TrainingStatus_stamp(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::TrainingStatus stamp(::warehouse_robot_interfaces::msg::TrainingStatus::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_result_path
{
public:
  explicit Init_TrainingStatus_result_path(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  Init_TrainingStatus_stamp result_path(::warehouse_robot_interfaces::msg::TrainingStatus::_result_path_type arg)
  {
    msg_.result_path = std::move(arg);
    return Init_TrainingStatus_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_score
{
public:
  explicit Init_TrainingStatus_score(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  Init_TrainingStatus_result_path score(::warehouse_robot_interfaces::msg::TrainingStatus::_score_type arg)
  {
    msg_.score = std::move(arg);
    return Init_TrainingStatus_result_path(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_progress
{
public:
  explicit Init_TrainingStatus_progress(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  Init_TrainingStatus_score progress(::warehouse_robot_interfaces::msg::TrainingStatus::_progress_type arg)
  {
    msg_.progress = std::move(arg);
    return Init_TrainingStatus_score(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_current_step
{
public:
  explicit Init_TrainingStatus_current_step(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  Init_TrainingStatus_progress current_step(::warehouse_robot_interfaces::msg::TrainingStatus::_current_step_type arg)
  {
    msg_.current_step = std::move(arg);
    return Init_TrainingStatus_progress(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_state_label
{
public:
  explicit Init_TrainingStatus_state_label(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  Init_TrainingStatus_current_step state_label(::warehouse_robot_interfaces::msg::TrainingStatus::_state_label_type arg)
  {
    msg_.state_label = std::move(arg);
    return Init_TrainingStatus_current_step(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_state
{
public:
  explicit Init_TrainingStatus_state(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  Init_TrainingStatus_state_label state(::warehouse_robot_interfaces::msg::TrainingStatus::_state_type arg)
  {
    msg_.state = std::move(arg);
    return Init_TrainingStatus_state_label(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_experiment_name
{
public:
  explicit Init_TrainingStatus_experiment_name(::warehouse_robot_interfaces::msg::TrainingStatus & msg)
  : msg_(msg)
  {}
  Init_TrainingStatus_state experiment_name(::warehouse_robot_interfaces::msg::TrainingStatus::_experiment_name_type arg)
  {
    msg_.experiment_name = std::move(arg);
    return Init_TrainingStatus_state(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

class Init_TrainingStatus_experiment_id
{
public:
  Init_TrainingStatus_experiment_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_TrainingStatus_experiment_name experiment_id(::warehouse_robot_interfaces::msg::TrainingStatus::_experiment_id_type arg)
  {
    msg_.experiment_id = std::move(arg);
    return Init_TrainingStatus_experiment_name(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TrainingStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::TrainingStatus>()
{
  return warehouse_robot_interfaces::msg::builder::Init_TrainingStatus_experiment_id();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__BUILDER_HPP_
