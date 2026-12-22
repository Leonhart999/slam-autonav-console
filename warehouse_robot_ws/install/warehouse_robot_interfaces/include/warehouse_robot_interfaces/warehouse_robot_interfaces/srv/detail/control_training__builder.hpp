// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/ControlTraining.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/control_training__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ControlTraining_Request_output_dir
{
public:
  explicit Init_ControlTraining_Request_output_dir(::warehouse_robot_interfaces::srv::ControlTraining_Request & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ControlTraining_Request output_dir(::warehouse_robot_interfaces::srv::ControlTraining_Request::_output_dir_type arg)
  {
    msg_.output_dir = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Request msg_;
};

class Init_ControlTraining_Request_evidence_json
{
public:
  explicit Init_ControlTraining_Request_evidence_json(::warehouse_robot_interfaces::srv::ControlTraining_Request & msg)
  : msg_(msg)
  {}
  Init_ControlTraining_Request_output_dir evidence_json(::warehouse_robot_interfaces::srv::ControlTraining_Request::_evidence_json_type arg)
  {
    msg_.evidence_json = std::move(arg);
    return Init_ControlTraining_Request_output_dir(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Request msg_;
};

class Init_ControlTraining_Request_class_batch
{
public:
  explicit Init_ControlTraining_Request_class_batch(::warehouse_robot_interfaces::srv::ControlTraining_Request & msg)
  : msg_(msg)
  {}
  Init_ControlTraining_Request_evidence_json class_batch(::warehouse_robot_interfaces::srv::ControlTraining_Request::_class_batch_type arg)
  {
    msg_.class_batch = std::move(arg);
    return Init_ControlTraining_Request_evidence_json(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Request msg_;
};

class Init_ControlTraining_Request_student_id
{
public:
  explicit Init_ControlTraining_Request_student_id(::warehouse_robot_interfaces::srv::ControlTraining_Request & msg)
  : msg_(msg)
  {}
  Init_ControlTraining_Request_class_batch student_id(::warehouse_robot_interfaces::srv::ControlTraining_Request::_student_id_type arg)
  {
    msg_.student_id = std::move(arg);
    return Init_ControlTraining_Request_class_batch(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Request msg_;
};

class Init_ControlTraining_Request_command
{
public:
  explicit Init_ControlTraining_Request_command(::warehouse_robot_interfaces::srv::ControlTraining_Request & msg)
  : msg_(msg)
  {}
  Init_ControlTraining_Request_student_id command(::warehouse_robot_interfaces::srv::ControlTraining_Request::_command_type arg)
  {
    msg_.command = std::move(arg);
    return Init_ControlTraining_Request_student_id(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Request msg_;
};

class Init_ControlTraining_Request_experiment_id
{
public:
  Init_ControlTraining_Request_experiment_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ControlTraining_Request_command experiment_id(::warehouse_robot_interfaces::srv::ControlTraining_Request::_experiment_id_type arg)
  {
    msg_.experiment_id = std::move(arg);
    return Init_ControlTraining_Request_command(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ControlTraining_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ControlTraining_Request_experiment_id();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ControlTraining_Response_message
{
public:
  explicit Init_ControlTraining_Response_message(::warehouse_robot_interfaces::srv::ControlTraining_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ControlTraining_Response message(::warehouse_robot_interfaces::srv::ControlTraining_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Response msg_;
};

class Init_ControlTraining_Response_result_path
{
public:
  explicit Init_ControlTraining_Response_result_path(::warehouse_robot_interfaces::srv::ControlTraining_Response & msg)
  : msg_(msg)
  {}
  Init_ControlTraining_Response_message result_path(::warehouse_robot_interfaces::srv::ControlTraining_Response::_result_path_type arg)
  {
    msg_.result_path = std::move(arg);
    return Init_ControlTraining_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Response msg_;
};

class Init_ControlTraining_Response_score
{
public:
  explicit Init_ControlTraining_Response_score(::warehouse_robot_interfaces::srv::ControlTraining_Response & msg)
  : msg_(msg)
  {}
  Init_ControlTraining_Response_result_path score(::warehouse_robot_interfaces::srv::ControlTraining_Response::_score_type arg)
  {
    msg_.score = std::move(arg);
    return Init_ControlTraining_Response_result_path(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Response msg_;
};

class Init_ControlTraining_Response_state
{
public:
  explicit Init_ControlTraining_Response_state(::warehouse_robot_interfaces::srv::ControlTraining_Response & msg)
  : msg_(msg)
  {}
  Init_ControlTraining_Response_score state(::warehouse_robot_interfaces::srv::ControlTraining_Response::_state_type arg)
  {
    msg_.state = std::move(arg);
    return Init_ControlTraining_Response_score(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Response msg_;
};

class Init_ControlTraining_Response_accepted
{
public:
  Init_ControlTraining_Response_accepted()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ControlTraining_Response_state accepted(::warehouse_robot_interfaces::srv::ControlTraining_Response::_accepted_type arg)
  {
    msg_.accepted = std::move(arg);
    return Init_ControlTraining_Response_state(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlTraining_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ControlTraining_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ControlTraining_Response_accepted();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__BUILDER_HPP_
