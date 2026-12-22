// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/LocalizationStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/localization_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_LocalizationStatus_stamp
{
public:
  explicit Init_LocalizationStatus_stamp(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::LocalizationStatus stamp(::warehouse_robot_interfaces::msg::LocalizationStatus::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_map_checksum
{
public:
  explicit Init_LocalizationStatus_map_checksum(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  Init_LocalizationStatus_stamp map_checksum(::warehouse_robot_interfaces::msg::LocalizationStatus::_map_checksum_type arg)
  {
    msg_.map_checksum = std::move(arg);
    return Init_LocalizationStatus_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_map_id
{
public:
  explicit Init_LocalizationStatus_map_id(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  Init_LocalizationStatus_map_checksum map_id(::warehouse_robot_interfaces::msg::LocalizationStatus::_map_id_type arg)
  {
    msg_.map_id = std::move(arg);
    return Init_LocalizationStatus_map_checksum(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_data_age_sec
{
public:
  explicit Init_LocalizationStatus_data_age_sec(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  Init_LocalizationStatus_map_id data_age_sec(::warehouse_robot_interfaces::msg::LocalizationStatus::_data_age_sec_type arg)
  {
    msg_.data_age_sec = std::move(arg);
    return Init_LocalizationStatus_map_id(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_yaw_variance
{
public:
  explicit Init_LocalizationStatus_yaw_variance(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  Init_LocalizationStatus_data_age_sec yaw_variance(::warehouse_robot_interfaces::msg::LocalizationStatus::_yaw_variance_type arg)
  {
    msg_.yaw_variance = std::move(arg);
    return Init_LocalizationStatus_data_age_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_position_variance
{
public:
  explicit Init_LocalizationStatus_position_variance(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  Init_LocalizationStatus_yaw_variance position_variance(::warehouse_robot_interfaces::msg::LocalizationStatus::_position_variance_type arg)
  {
    msg_.position_variance = std::move(arg);
    return Init_LocalizationStatus_yaw_variance(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_state_label
{
public:
  explicit Init_LocalizationStatus_state_label(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  Init_LocalizationStatus_position_variance state_label(::warehouse_robot_interfaces::msg::LocalizationStatus::_state_label_type arg)
  {
    msg_.state_label = std::move(arg);
    return Init_LocalizationStatus_position_variance(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_state
{
public:
  explicit Init_LocalizationStatus_state(::warehouse_robot_interfaces::msg::LocalizationStatus & msg)
  : msg_(msg)
  {}
  Init_LocalizationStatus_state_label state(::warehouse_robot_interfaces::msg::LocalizationStatus::_state_type arg)
  {
    msg_.state = std::move(arg);
    return Init_LocalizationStatus_state_label(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

class Init_LocalizationStatus_localized
{
public:
  Init_LocalizationStatus_localized()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_LocalizationStatus_state localized(::warehouse_robot_interfaces::msg::LocalizationStatus::_localized_type arg)
  {
    msg_.localized = std::move(arg);
    return Init_LocalizationStatus_state(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::LocalizationStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::LocalizationStatus>()
{
  return warehouse_robot_interfaces::msg::builder::Init_LocalizationStatus_localized();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__BUILDER_HPP_
