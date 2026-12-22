// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from warehouse_robot_interfaces:msg/TransportFaultStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__BUILDER_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "warehouse_robot_interfaces/msg/detail/transport_fault_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace warehouse_robot_interfaces
{

namespace msg
{

namespace builder
{

class Init_TransportFaultStatus_stamp
{
public:
  explicit Init_TransportFaultStatus_stamp(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  ::warehouse_robot_interfaces::msg::TransportFaultStatus stamp(::warehouse_robot_interfaces::msg::TransportFaultStatus::_stamp_type arg)
  {
    msg_.stamp = std::move(arg);
    return std::move(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_duplicated_count
{
public:
  explicit Init_TransportFaultStatus_duplicated_count(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_stamp duplicated_count(::warehouse_robot_interfaces::msg::TransportFaultStatus::_duplicated_count_type arg)
  {
    msg_.duplicated_count = std::move(arg);
    return Init_TransportFaultStatus_stamp(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_dropped_count
{
public:
  explicit Init_TransportFaultStatus_dropped_count(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_duplicated_count dropped_count(::warehouse_robot_interfaces::msg::TransportFaultStatus::_dropped_count_type arg)
  {
    msg_.dropped_count = std::move(arg);
    return Init_TransportFaultStatus_duplicated_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_forwarded_count
{
public:
  explicit Init_TransportFaultStatus_forwarded_count(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_dropped_count forwarded_count(::warehouse_robot_interfaces::msg::TransportFaultStatus::_forwarded_count_type arg)
  {
    msg_.forwarded_count = std::move(arg);
    return Init_TransportFaultStatus_dropped_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_received_count
{
public:
  explicit Init_TransportFaultStatus_received_count(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_forwarded_count received_count(::warehouse_robot_interfaces::msg::TransportFaultStatus::_received_count_type arg)
  {
    msg_.received_count = std::move(arg);
    return Init_TransportFaultStatus_forwarded_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_seed
{
public:
  explicit Init_TransportFaultStatus_seed(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_received_count seed(::warehouse_robot_interfaces::msg::TransportFaultStatus::_seed_type arg)
  {
    msg_.seed = std::move(arg);
    return Init_TransportFaultStatus_received_count(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_remaining_sec
{
public:
  explicit Init_TransportFaultStatus_remaining_sec(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_seed remaining_sec(::warehouse_robot_interfaces::msg::TransportFaultStatus::_remaining_sec_type arg)
  {
    msg_.remaining_sec = std::move(arg);
    return Init_TransportFaultStatus_seed(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_duration_sec
{
public:
  explicit Init_TransportFaultStatus_duration_sec(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_remaining_sec duration_sec(::warehouse_robot_interfaces::msg::TransportFaultStatus::_duration_sec_type arg)
  {
    msg_.duration_sec = std::move(arg);
    return Init_TransportFaultStatus_remaining_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_value
{
public:
  explicit Init_TransportFaultStatus_value(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_duration_sec value(::warehouse_robot_interfaces::msg::TransportFaultStatus::_value_type arg)
  {
    msg_.value = std::move(arg);
    return Init_TransportFaultStatus_duration_sec(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_active
{
public:
  explicit Init_TransportFaultStatus_active(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_value active(::warehouse_robot_interfaces::msg::TransportFaultStatus::_active_type arg)
  {
    msg_.active = std::move(arg);
    return Init_TransportFaultStatus_value(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_fault_type
{
public:
  explicit Init_TransportFaultStatus_fault_type(::warehouse_robot_interfaces::msg::TransportFaultStatus & msg)
  : msg_(msg)
  {}
  Init_TransportFaultStatus_active fault_type(::warehouse_robot_interfaces::msg::TransportFaultStatus::_fault_type_type arg)
  {
    msg_.fault_type = std::move(arg);
    return Init_TransportFaultStatus_active(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

class Init_TransportFaultStatus_target
{
public:
  Init_TransportFaultStatus_target()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_TransportFaultStatus_fault_type target(::warehouse_robot_interfaces::msg::TransportFaultStatus::_target_type arg)
  {
    msg_.target = std::move(arg);
    return Init_TransportFaultStatus_fault_type(msg_);
  }

private:
  ::warehouse_robot_interfaces::msg::TransportFaultStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::warehouse_robot_interfaces::msg::TransportFaultStatus>()
{
  return warehouse_robot_interfaces::msg::builder::Init_TransportFaultStatus_target();
}

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__BUILDER_HPP_
