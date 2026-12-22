// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/ConfigurationSnapshot.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/configuration_snapshot__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_ConfigurationSnapshot_stamp
{
public:
  explicit Init_ConfigurationSnapshot_stamp(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot stamp(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_snapshot_path
{
public:
  explicit Init_ConfigurationSnapshot_snapshot_path(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_stamp snapshot_path(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_snapshot_path_type arg)
  {
    msg_.snapshot_path = std::move(arg);
    return Init_ConfigurationSnapshot_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_configuration_checksum
{
public:
  explicit Init_ConfigurationSnapshot_configuration_checksum(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_snapshot_path configuration_checksum(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_configuration_checksum_type arg)
  {
    msg_.configuration_checksum = std::move(arg);
    return Init_ConfigurationSnapshot_snapshot_path(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_map_checksum
{
public:
  explicit Init_ConfigurationSnapshot_map_checksum(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_configuration_checksum map_checksum(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_map_checksum_type arg)
  {
    msg_.map_checksum = std::move(arg);
    return Init_ConfigurationSnapshot_configuration_checksum(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_map_id
{
public:
  explicit Init_ConfigurationSnapshot_map_id(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_map_checksum map_id(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_map_id_type arg)
  {
    msg_.map_id = std::move(arg);
    return Init_ConfigurationSnapshot_map_checksum(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_profile_name
{
public:
  explicit Init_ConfigurationSnapshot_profile_name(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_map_id profile_name(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_profile_name_type arg)
  {
    msg_.profile_name = std::move(arg);
    return Init_ConfigurationSnapshot_map_id(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_run_mode
{
public:
  explicit Init_ConfigurationSnapshot_run_mode(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_profile_name run_mode(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_run_mode_type arg)
  {
    msg_.run_mode = std::move(arg);
    return Init_ConfigurationSnapshot_profile_name(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_git_commit
{
public:
  explicit Init_ConfigurationSnapshot_git_commit(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_run_mode git_commit(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_git_commit_type arg)
  {
    msg_.git_commit = std::move(arg);
    return Init_ConfigurationSnapshot_run_mode(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_software_version
{
public:
  explicit Init_ConfigurationSnapshot_software_version(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_git_commit software_version(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_software_version_type arg)
  {
    msg_.software_version = std::move(arg);
    return Init_ConfigurationSnapshot_git_commit(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_schema_version
{
public:
  explicit Init_ConfigurationSnapshot_schema_version(::warehouse_robot_interfaces::msg::ConfigurationSnapshot & msg)
  : msg_(msg)
  {}
  Init_ConfigurationSnapshot_software_version schema_version(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_schema_version_type arg)
  {
    msg_.schema_version = std::move(arg);
    return Init_ConfigurationSnapshot_software_version(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

class Init_ConfigurationSnapshot_snapshot_id
{
public:
  Init_ConfigurationSnapshot_snapshot_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ConfigurationSnapshot_schema_version snapshot_id(::warehouse_robot_interfaces::msg::ConfigurationSnapshot::_snapshot_id_type arg)
  {
    msg_.snapshot_id = std::move(arg);
    return Init_ConfigurationSnapshot_schema_version(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::ConfigurationSnapshot msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::ConfigurationSnapshot>()
{
  return warehouse_robot_interfaces::msg::builder::Init_ConfigurationSnapshot_snapshot_id();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__BUILDER_HPP_
