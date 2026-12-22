// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/CaptureConfiguration.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/capture_configuration__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_CaptureConfiguration_Request_output_dir
{
public:
  explicit Init_CaptureConfiguration_Request_output_dir(::warehouse_robot_interfaces::srv::CaptureConfiguration_Request & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Request output_dir(::warehouse_robot_interfaces::srv::CaptureConfiguration_Request::_output_dir_type arg)
  {
    msg_.output_dir = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Request msg_;
};

class Init_CaptureConfiguration_Request_reason
{
public:
  Init_CaptureConfiguration_Request_reason()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_CaptureConfiguration_Request_output_dir reason(::warehouse_robot_interfaces::srv::CaptureConfiguration_Request::_reason_type arg)
  {
    msg_.reason = std::move(arg);
    return Init_CaptureConfiguration_Request_output_dir(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::CaptureConfiguration_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_CaptureConfiguration_Request_reason();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_CaptureConfiguration_Response_message
{
public:
  explicit Init_CaptureConfiguration_Response_message(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Response message(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Response msg_;
};

class Init_CaptureConfiguration_Response_configuration_checksum
{
public:
  explicit Init_CaptureConfiguration_Response_configuration_checksum(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response & msg)
  : msg_(msg)
  {}
  Init_CaptureConfiguration_Response_message configuration_checksum(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response::_configuration_checksum_type arg)
  {
    msg_.configuration_checksum = std::move(arg);
    return Init_CaptureConfiguration_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Response msg_;
};

class Init_CaptureConfiguration_Response_snapshot_path
{
public:
  explicit Init_CaptureConfiguration_Response_snapshot_path(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response & msg)
  : msg_(msg)
  {}
  Init_CaptureConfiguration_Response_configuration_checksum snapshot_path(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response::_snapshot_path_type arg)
  {
    msg_.snapshot_path = std::move(arg);
    return Init_CaptureConfiguration_Response_configuration_checksum(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Response msg_;
};

class Init_CaptureConfiguration_Response_snapshot_id
{
public:
  explicit Init_CaptureConfiguration_Response_snapshot_id(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response & msg)
  : msg_(msg)
  {}
  Init_CaptureConfiguration_Response_snapshot_path snapshot_id(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response::_snapshot_id_type arg)
  {
    msg_.snapshot_id = std::move(arg);
    return Init_CaptureConfiguration_Response_snapshot_path(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Response msg_;
};

class Init_CaptureConfiguration_Response_success
{
public:
  Init_CaptureConfiguration_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_CaptureConfiguration_Response_snapshot_id success(::warehouse_robot_interfaces::srv::CaptureConfiguration_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_CaptureConfiguration_Response_snapshot_id(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::CaptureConfiguration_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::CaptureConfiguration_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_CaptureConfiguration_Response_success();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__BUILDER_HPP_
