// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/MissionStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_STATUS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/mission_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_MissionStatus_stamp
{
public:
  explicit Init_MissionStatus_stamp(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::MissionStatus stamp(::warehouse_robot_interfaces::msg::MissionStatus::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_current_pose
{
public:
  explicit Init_MissionStatus_current_pose(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_stamp current_pose(::warehouse_robot_interfaces::msg::MissionStatus::_current_pose_type arg)
  {
    msg_.current_pose = std::move(arg);
    return Init_MissionStatus_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_retry_count
{
public:
  explicit Init_MissionStatus_retry_count(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_current_pose retry_count(::warehouse_robot_interfaces::msg::MissionStatus::_retry_count_type arg)
  {
    msg_.retry_count = std::move(arg);
    return Init_MissionStatus_current_pose(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_error_message
{
public:
  explicit Init_MissionStatus_error_message(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_retry_count error_message(::warehouse_robot_interfaces::msg::MissionStatus::_error_message_type arg)
  {
    msg_.error_message = std::move(arg);
    return Init_MissionStatus_retry_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_error_code
{
public:
  explicit Init_MissionStatus_error_code(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_error_message error_code(::warehouse_robot_interfaces::msg::MissionStatus::_error_code_type arg)
  {
    msg_.error_code = std::move(arg);
    return Init_MissionStatus_error_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_progress
{
public:
  explicit Init_MissionStatus_progress(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_error_code progress(::warehouse_robot_interfaces::msg::MissionStatus::_progress_type arg)
  {
    msg_.progress = std::move(arg);
    return Init_MissionStatus_error_code(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_stage
{
public:
  explicit Init_MissionStatus_stage(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_progress stage(::warehouse_robot_interfaces::msg::MissionStatus::_stage_type arg)
  {
    msg_.stage = std::move(arg);
    return Init_MissionStatus_progress(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_state_label
{
public:
  explicit Init_MissionStatus_state_label(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_stage state_label(::warehouse_robot_interfaces::msg::MissionStatus::_state_label_type arg)
  {
    msg_.state_label = std::move(arg);
    return Init_MissionStatus_stage(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_state
{
public:
  explicit Init_MissionStatus_state(::warehouse_robot_interfaces::msg::MissionStatus & msg)
  : msg_(msg)
  {}
  Init_MissionStatus_state_label state(::warehouse_robot_interfaces::msg::MissionStatus::_state_type arg)
  {
    msg_.state = std::move(arg);
    return Init_MissionStatus_state_label(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

class Init_MissionStatus_mission_id
{
public:
  Init_MissionStatus_mission_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_MissionStatus_state mission_id(::warehouse_robot_interfaces::msg::MissionStatus::_mission_id_type arg)
  {
    msg_.mission_id = std::move(arg);
    return Init_MissionStatus_state(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::MissionStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::MissionStatus>()
{
  return warehouse_robot_interfaces::msg::builder::Init_MissionStatus_mission_id();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_STATUS__BUILDER_HPP_
