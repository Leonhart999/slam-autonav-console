// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:srv/ExportReport.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__EXPORT_REPORT__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__EXPORT_REPORT__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/srv/detail/export_report__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ExportReport_Request_output_dir
{
public:
  Init_ExportReport_Request_output_dir()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::warehouse_robot_interfaces::srv::ExportReport_Request output_dir(::warehouse_robot_interfaces::srv::ExportReport_Request::_output_dir_type arg)
  {
    msg_.output_dir = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ExportReport_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ExportReport_Request>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ExportReport_Request_output_dir();
}

}  // namespace warehouse_robot_interfaces


namespace warehouse_robot_interfaces
{

namespace srv
{

namespace builder
{

class Init_ExportReport_Response_message
{
public:
  explicit Init_ExportReport_Response_message(::warehouse_robot_interfaces::srv::ExportReport_Response & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::srv::ExportReport_Response message(::warehouse_robot_interfaces::srv::ExportReport_Response::_message_type arg)
  {
    msg_.message = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ExportReport_Response msg_;
};

class Init_ExportReport_Response_report_path
{
public:
  explicit Init_ExportReport_Response_report_path(::warehouse_robot_interfaces::srv::ExportReport_Response & msg)
  : msg_(msg)
  {}
  Init_ExportReport_Response_message report_path(::warehouse_robot_interfaces::srv::ExportReport_Response::_report_path_type arg)
  {
    msg_.report_path = std::move(arg);
    return Init_ExportReport_Response_message(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ExportReport_Response msg_;
};

class Init_ExportReport_Response_success
{
public:
  Init_ExportReport_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ExportReport_Response_report_path success(::warehouse_robot_interfaces::srv::ExportReport_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_ExportReport_Response_report_path(msg_);
  }

private:
  ::warehouse_robot_interfaces::srv::ExportReport_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::srv::ExportReport_Response>()
{
  return warehouse_robot_interfaces::srv::builder::Init_ExportReport_Response_success();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__EXPORT_REPORT__BUILDER_HPP_
