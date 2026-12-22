// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:action/RunScenario.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__RUN_SCENARIO__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__RUN_SCENARIO__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/action/detail/run_scenario__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_Goal_repeats
{
public:
  explicit Init_RunScenario_Goal_repeats(::warehouse_robot_interfaces::action::RunScenario_Goal & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_Goal repeats(::warehouse_robot_interfaces::action::RunScenario_Goal::_repeats_type arg)
  {
    msg_.repeats = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Goal msg_;
};

class Init_RunScenario_Goal_result_dir
{
public:
  explicit Init_RunScenario_Goal_result_dir(::warehouse_robot_interfaces::action::RunScenario_Goal & msg)
  : msg_(msg)
  {}
  Init_RunScenario_Goal_repeats result_dir(::warehouse_robot_interfaces::action::RunScenario_Goal::_result_dir_type arg)
  {
    msg_.result_dir = std::move(arg);
    return Init_RunScenario_Goal_repeats(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Goal msg_;
};

class Init_RunScenario_Goal_scenario_file
{
public:
  Init_RunScenario_Goal_scenario_file()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RunScenario_Goal_result_dir scenario_file(::warehouse_robot_interfaces::action::RunScenario_Goal::_scenario_file_type arg)
  {
    msg_.scenario_file = std::move(arg);
    return Init_RunScenario_Goal_result_dir(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Goal msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_Goal>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_Goal_scenario_file();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_Result_message
{
public:
  explicit Init_RunScenario_Result_message(::warehouse_robot_interfaces::action::RunScenario_Result & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_Result message(::warehouse_robot_interfaces::action::RunScenario_Result::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Result msg_;
};

class Init_RunScenario_Result_report_path
{
public:
  explicit Init_RunScenario_Result_report_path(::warehouse_robot_interfaces::action::RunScenario_Result & msg)
  : msg_(msg)
  {}
  Init_RunScenario_Result_message report_path(::warehouse_robot_interfaces::action::RunScenario_Result::_report_path_type arg)
  {
    msg_.report_path = std::move(arg);
    return Init_RunScenario_Result_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Result msg_;
};

class Init_RunScenario_Result_success
{
public:
  Init_RunScenario_Result_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RunScenario_Result_report_path success(::warehouse_robot_interfaces::action::RunScenario_Result::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_RunScenario_Result_report_path(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Result msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_Result>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_Result_success();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_Feedback_iteration
{
public:
  explicit Init_RunScenario_Feedback_iteration(::warehouse_robot_interfaces::action::RunScenario_Feedback & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_Feedback iteration(::warehouse_robot_interfaces::action::RunScenario_Feedback::_iteration_type arg)
  {
    msg_.iteration = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Feedback msg_;
};

class Init_RunScenario_Feedback_progress
{
public:
  explicit Init_RunScenario_Feedback_progress(::warehouse_robot_interfaces::action::RunScenario_Feedback & msg)
  : msg_(msg)
  {}
  Init_RunScenario_Feedback_iteration progress(::warehouse_robot_interfaces::action::RunScenario_Feedback::_progress_type arg)
  {
    msg_.progress = std::move(arg);
    return Init_RunScenario_Feedback_iteration(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Feedback msg_;
};

class Init_RunScenario_Feedback_stage
{
public:
  Init_RunScenario_Feedback_stage()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RunScenario_Feedback_progress stage(::warehouse_robot_interfaces::action::RunScenario_Feedback::_stage_type arg)
  {
    msg_.stage = std::move(arg);
    return Init_RunScenario_Feedback_progress(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_Feedback msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_Feedback>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_Feedback_stage();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_SendGoal_Request_goal
{
public:
  explicit Init_RunScenario_SendGoal_Request_goal(::warehouse_robot_interfaces::action::RunScenario_SendGoal_Request & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_SendGoal_Request goal(::warehouse_robot_interfaces::action::RunScenario_SendGoal_Request::_goal_type arg)
  {
    msg_.goal = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_SendGoal_Request msg_;
};

class Init_RunScenario_SendGoal_Request_goal_id
{
public:
  Init_RunScenario_SendGoal_Request_goal_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RunScenario_SendGoal_Request_goal goal_id(::warehouse_robot_interfaces::action::RunScenario_SendGoal_Request::_goal_id_type arg)
  {
    msg_.goal_id = std::move(arg);
    return Init_RunScenario_SendGoal_Request_goal(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_SendGoal_Request msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_SendGoal_Request>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_SendGoal_Request_goal_id();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_SendGoal_Response_stamp
{
public:
  explicit Init_RunScenario_SendGoal_Response_stamp(::warehouse_robot_interfaces::action::RunScenario_SendGoal_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_SendGoal_Response stamp(::warehouse_robot_interfaces::action::RunScenario_SendGoal_Response::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_SendGoal_Response msg_;
};

class Init_RunScenario_SendGoal_Response_accepted
{
public:
  Init_RunScenario_SendGoal_Response_accepted()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RunScenario_SendGoal_Response_stamp accepted(::warehouse_robot_interfaces::action::RunScenario_SendGoal_Response::_accepted_type arg)
  {
    msg_.accepted = std::move(arg);
    return Init_RunScenario_SendGoal_Response_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_SendGoal_Response msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_SendGoal_Response>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_SendGoal_Response_accepted();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_GetResult_Request_goal_id
{
public:
  Init_RunScenario_GetResult_Request_goal_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_GetResult_Request goal_id(::warehouse_robot_interfaces::action::RunScenario_GetResult_Request::_goal_id_type arg)
  {
    msg_.goal_id = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_GetResult_Request msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_GetResult_Request>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_GetResult_Request_goal_id();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_GetResult_Response_result
{
public:
  explicit Init_RunScenario_GetResult_Response_result(::warehouse_robot_interfaces::action::RunScenario_GetResult_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_GetResult_Response result(::warehouse_robot_interfaces::action::RunScenario_GetResult_Response::_result_type arg)
  {
    msg_.result = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_GetResult_Response msg_;
};

class Init_RunScenario_GetResult_Response_status
{
public:
  Init_RunScenario_GetResult_Response_status()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RunScenario_GetResult_Response_result status(::warehouse_robot_interfaces::action::RunScenario_GetResult_Response::_status_type arg)
  {
    msg_.status = std::move(arg);
    return Init_RunScenario_GetResult_Response_result(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_GetResult_Response msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_GetResult_Response>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_GetResult_Response_status();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_RunScenario_FeedbackMessage_feedback
{
public:
  explicit Init_RunScenario_FeedbackMessage_feedback(::warehouse_robot_interfaces::action::RunScenario_FeedbackMessage & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::RunScenario_FeedbackMessage feedback(::warehouse_robot_interfaces::action::RunScenario_FeedbackMessage::_feedback_type arg)
  {
    msg_.feedback = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_FeedbackMessage msg_;
};

class Init_RunScenario_FeedbackMessage_goal_id
{
public:
  Init_RunScenario_FeedbackMessage_goal_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RunScenario_FeedbackMessage_feedback goal_id(::warehouse_robot_interfaces::action::RunScenario_FeedbackMessage::_goal_id_type arg)
  {
    msg_.goal_id = std::move(arg);
    return Init_RunScenario_FeedbackMessage_feedback(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::RunScenario_FeedbackMessage msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::RunScenario_FeedbackMessage>()
{
  return warehouse_robot_interfaces::action::builder::Init_RunScenario_FeedbackMessage_goal_id();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__RUN_SCENARIO__BUILDER_HPP_
