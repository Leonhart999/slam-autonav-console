// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/SetScenario.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__SET_SCENARIO__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__SET_SCENARIO__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/set_scenario__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_SetScenario_Request_scenario_name
{
public:
  Init_SetScenario_Request_scenario_name()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::warehouse_robot_interfaces::srv::SetScenario_Request scenario_name(::warehouse_robot_interfaces::srv::SetScenario_Request::_scenario_name_type arg)
  {
    msg_.scenario_name = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::SetScenario_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::SetScenario_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_SetScenario_Request_scenario_name();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_SetScenario_Response_message
{
public:
  explicit Init_SetScenario_Response_message(::warehouse_robot_interfaces::srv::SetScenario_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::SetScenario_Response message(::warehouse_robot_interfaces::srv::SetScenario_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::SetScenario_Response msg_;
};

class Init_SetScenario_Response_active_scenario
{
public:
  explicit Init_SetScenario_Response_active_scenario(::warehouse_robot_interfaces::srv::SetScenario_Response & msg)
  : msg_(msg)
  {}
  Init_SetScenario_Response_message active_scenario(::warehouse_robot_interfaces::srv::SetScenario_Response::_active_scenario_type arg)
  {
    msg_.active_scenario = std::move(arg);
    return Init_SetScenario_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::SetScenario_Response msg_;
};

class Init_SetScenario_Response_success
{
public:
  Init_SetScenario_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_SetScenario_Response_active_scenario success(::warehouse_robot_interfaces::srv::SetScenario_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_SetScenario_Response_active_scenario(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::SetScenario_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::SetScenario_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_SetScenario_Response_success();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__SET_SCENARIO__BUILDER_HPP_
