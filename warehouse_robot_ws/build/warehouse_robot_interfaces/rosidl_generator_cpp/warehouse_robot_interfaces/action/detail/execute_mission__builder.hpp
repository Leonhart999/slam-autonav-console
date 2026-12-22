// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:action/ExecuteMission.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/action/detail/execute_mission__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_Goal_charger
{
public:
  explicit Init_ExecuteMission_Goal_charger(::warehouse_robot_interfaces::action::ExecuteMission_Goal & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_Goal charger(::warehouse_robot_interfaces::action::ExecuteMission_Goal::_charger_type arg)
  {
    msg_.charger = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Goal msg_;
};

class Init_ExecuteMission_Goal_dropoff
{
public:
  explicit Init_ExecuteMission_Goal_dropoff(::warehouse_robot_interfaces::action::ExecuteMission_Goal & msg)
  : msg_(msg)
  {}
  Init_ExecuteMission_Goal_charger dropoff(::warehouse_robot_interfaces::action::ExecuteMission_Goal::_dropoff_type arg)
  {
    msg_.dropoff = std::move(arg);
    return Init_ExecuteMission_Goal_charger(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Goal msg_;
};

class Init_ExecuteMission_Goal_pickup
{
public:
  Init_ExecuteMission_Goal_pickup()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExecuteMission_Goal_dropoff pickup(::warehouse_robot_interfaces::action::ExecuteMission_Goal::_pickup_type arg)
  {
    msg_.pickup = std::move(arg);
    return Init_ExecuteMission_Goal_dropoff(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Goal msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_Goal>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_Goal_pickup();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_Result_message
{
public:
  explicit Init_ExecuteMission_Result_message(::warehouse_robot_interfaces::action::ExecuteMission_Result & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_Result message(::warehouse_robot_interfaces::action::ExecuteMission_Result::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Result msg_;
};

class Init_ExecuteMission_Result_final_state
{
public:
  explicit Init_ExecuteMission_Result_final_state(::warehouse_robot_interfaces::action::ExecuteMission_Result & msg)
  : msg_(msg)
  {}
  Init_ExecuteMission_Result_message final_state(::warehouse_robot_interfaces::action::ExecuteMission_Result::_final_state_type arg)
  {
    msg_.final_state = std::move(arg);
    return Init_ExecuteMission_Result_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Result msg_;
};

class Init_ExecuteMission_Result_success
{
public:
  Init_ExecuteMission_Result_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExecuteMission_Result_final_state success(::warehouse_robot_interfaces::action::ExecuteMission_Result::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_ExecuteMission_Result_final_state(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Result msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_Result>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_Result_success();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_Feedback_current_pose
{
public:
  explicit Init_ExecuteMission_Feedback_current_pose(::warehouse_robot_interfaces::action::ExecuteMission_Feedback & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_Feedback current_pose(::warehouse_robot_interfaces::action::ExecuteMission_Feedback::_current_pose_type arg)
  {
    msg_.current_pose = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Feedback msg_;
};

class Init_ExecuteMission_Feedback_progress
{
public:
  explicit Init_ExecuteMission_Feedback_progress(::warehouse_robot_interfaces::action::ExecuteMission_Feedback & msg)
  : msg_(msg)
  {}
  Init_ExecuteMission_Feedback_current_pose progress(::warehouse_robot_interfaces::action::ExecuteMission_Feedback::_progress_type arg)
  {
    msg_.progress = std::move(arg);
    return Init_ExecuteMission_Feedback_current_pose(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Feedback msg_;
};

class Init_ExecuteMission_Feedback_stage
{
public:
  Init_ExecuteMission_Feedback_stage()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExecuteMission_Feedback_progress stage(::warehouse_robot_interfaces::action::ExecuteMission_Feedback::_stage_type arg)
  {
    msg_.stage = std::move(arg);
    return Init_ExecuteMission_Feedback_progress(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_Feedback msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_Feedback>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_Feedback_stage();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_SendGoal_Request_goal
{
public:
  explicit Init_ExecuteMission_SendGoal_Request_goal(::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request goal(::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request::_goal_type arg)
  {
    msg_.goal = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request msg_;
};

class Init_ExecuteMission_SendGoal_Request_goal_id
{
public:
  Init_ExecuteMission_SendGoal_Request_goal_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExecuteMission_SendGoal_Request_goal goal_id(::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request::_goal_id_type arg)
  {
    msg_.goal_id = std::move(arg);
    return Init_ExecuteMission_SendGoal_Request_goal(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_SendGoal_Request_goal_id();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_SendGoal_Response_stamp
{
public:
  explicit Init_ExecuteMission_SendGoal_Response_stamp(::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response stamp(::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response msg_;
};

class Init_ExecuteMission_SendGoal_Response_accepted
{
public:
  Init_ExecuteMission_SendGoal_Response_accepted()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExecuteMission_SendGoal_Response_stamp accepted(::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response::_accepted_type arg)
  {
    msg_.accepted = std::move(arg);
    return Init_ExecuteMission_SendGoal_Response_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_SendGoal_Response_accepted();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_GetResult_Request_goal_id
{
public:
  Init_ExecuteMission_GetResult_Request_goal_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request goal_id(::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request::_goal_id_type arg)
  {
    msg_.goal_id = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_GetResult_Request_goal_id();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_GetResult_Response_result
{
public:
  explicit Init_ExecuteMission_GetResult_Response_result(::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response result(::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response::_result_type arg)
  {
    msg_.result = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response msg_;
};

class Init_ExecuteMission_GetResult_Response_status
{
public:
  Init_ExecuteMission_GetResult_Response_status()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExecuteMission_GetResult_Response_result status(::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response::_status_type arg)
  {
    msg_.status = std::move(arg);
    return Init_ExecuteMission_GetResult_Response_result(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_GetResult_Response_status();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace action
{

namespace builder
{

class Init_ExecuteMission_FeedbackMessage_feedback
{
public:
  explicit Init_ExecuteMission_FeedbackMessage_feedback(::warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage feedback(::warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage::_feedback_type arg)
  {
    msg_.feedback = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage msg_;
};

class Init_ExecuteMission_FeedbackMessage_goal_id
{
public:
  Init_ExecuteMission_FeedbackMessage_goal_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExecuteMission_FeedbackMessage_feedback goal_id(::warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage::_goal_id_type arg)
  {
    msg_.goal_id = std::move(arg);
    return Init_ExecuteMission_FeedbackMessage_feedback(msg_);
  }

private:
  ::warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage msg_;
};

}  // namespace builder

}  // namespace action

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage>()
{
  return warehouse_robot_interfaces::action::builder::Init_ExecuteMission_FeedbackMessage_goal_id();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__BUILDER_HPP_
