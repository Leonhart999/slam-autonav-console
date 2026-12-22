// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/ControlMission.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/control_mission__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ControlMission_Request_command
{
public:
  explicit Init_ControlMission_Request_command(::warehouse_robot_interfaces::srv::ControlMission_Request & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ControlMission_Request command(::warehouse_robot_interfaces::srv::ControlMission_Request::_command_type arg)
  {
    msg_.command = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlMission_Request msg_;
};

class Init_ControlMission_Request_mission_id
{
public:
  Init_ControlMission_Request_mission_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ControlMission_Request_command mission_id(::warehouse_robot_interfaces::srv::ControlMission_Request::_mission_id_type arg)
  {
    msg_.mission_id = std::move(arg);
    return Init_ControlMission_Request_command(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlMission_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ControlMission_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ControlMission_Request_mission_id();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ControlMission_Response_message
{
public:
  explicit Init_ControlMission_Response_message(::warehouse_robot_interfaces::srv::ControlMission_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ControlMission_Response message(::warehouse_robot_interfaces::srv::ControlMission_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlMission_Response msg_;
};

class Init_ControlMission_Response_state
{
public:
  explicit Init_ControlMission_Response_state(::warehouse_robot_interfaces::srv::ControlMission_Response & msg)
  : msg_(msg)
  {}
  Init_ControlMission_Response_message state(::warehouse_robot_interfaces::srv::ControlMission_Response::_state_type arg)
  {
    msg_.state = std::move(arg);
    return Init_ControlMission_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlMission_Response msg_;
};

class Init_ControlMission_Response_accepted
{
public:
  Init_ControlMission_Response_accepted()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ControlMission_Response_state accepted(::warehouse_robot_interfaces::srv::ControlMission_Response::_accepted_type arg)
  {
    msg_.accepted = std::move(arg);
    return Init_ControlMission_Response_state(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ControlMission_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ControlMission_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ControlMission_Response_accepted();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__BUILDER_HPP_
