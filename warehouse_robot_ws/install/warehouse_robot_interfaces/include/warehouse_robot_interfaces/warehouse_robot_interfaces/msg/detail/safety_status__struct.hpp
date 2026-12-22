// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/SafetyStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__msg__SafetyStatus __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__SafetyStatus __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct SafetyStatus_
{
  using Type = SafetyStatus_<ContainerAllocator>;

  explicit SafetyStatus_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->command_allowed = false;
      this->latched = false;
      this->reason = "";
      this->emergency_stop = false;
      this->bumper_pressed = false;
      this->localization_required = false;
      this->scan_age_sec = 0.0;
      this->odom_age_sec = 0.0;
      this->battery_age_sec = 0.0;
      this->localization_age_sec = 0.0;
    }
  }

  explicit SafetyStatus_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : reason(_alloc),
    stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->command_allowed = false;
      this->latched = false;
      this->reason = "";
      this->emergency_stop = false;
      this->bumper_pressed = false;
      this->localization_required = false;
      this->scan_age_sec = 0.0;
      this->odom_age_sec = 0.0;
      this->battery_age_sec = 0.0;
      this->localization_age_sec = 0.0;
    }
  }

  // field types and members
  using _command_allowed_type =
    bool;
  _command_allowed_type command_allowed;
  using _latched_type =
    bool;
  _latched_type latched;
  using _reason_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _reason_type reason;
  using _emergency_stop_type =
    bool;
  _emergency_stop_type emergency_stop;
  using _bumper_pressed_type =
    bool;
  _bumper_pressed_type bumper_pressed;
  using _localization_required_type =
    bool;
  _localization_required_type localization_required;
  using _scan_age_sec_type =
    double;
  _scan_age_sec_type scan_age_sec;
  using _odom_age_sec_type =
    double;
  _odom_age_sec_type odom_age_sec;
  using _battery_age_sec_type =
    double;
  _battery_age_sec_type battery_age_sec;
  using _localization_age_sec_type =
    double;
  _localization_age_sec_type localization_age_sec;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__command_allowed(
    const bool & _arg)
  {
    this->command_allowed = _arg;
    return *this;
  }
  Type & set__latched(
    const bool & _arg)
  {
    this->latched = _arg;
    return *this;
  }
  Type & set__reason(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->reason = _arg;
    return *this;
  }
  Type & set__emergency_stop(
    const bool & _arg)
  {
    this->emergency_stop = _arg;
    return *this;
  }
  Type & set__bumper_pressed(
    const bool & _arg)
  {
    this->bumper_pressed = _arg;
    return *this;
  }
  Type & set__localization_required(
    const bool & _arg)
  {
    this->localization_required = _arg;
    return *this;
  }
  Type & set__scan_age_sec(
    const double & _arg)
  {
    this->scan_age_sec = _arg;
    return *this;
  }
  Type & set__odom_age_sec(
    const double & _arg)
  {
    this->odom_age_sec = _arg;
    return *this;
  }
  Type & set__battery_age_sec(
    const double & _arg)
  {
    this->battery_age_sec = _arg;
    return *this;
  }
  Type & set__localization_age_sec(
    const double & _arg)
  {
    this->localization_age_sec = _arg;
    return *this;
  }
  Type & set__stamp(
    const builtin_interfaces::msg::Time_<ContainerAllocator> & _arg)
  {
    this->stamp = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__SafetyStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__SafetyStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::SafetyStatus_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const SafetyStatus_ & other) const
  {
    if (this->command_allowed != other.command_allowed) {
      return false;
    }
    if (this->latched != other.latched) {
      return false;
    }
    if (this->reason != other.reason) {
      return false;
    }
    if (this->emergency_stop != other.emergency_stop) {
      return false;
    }
    if (this->bumper_pressed != other.bumper_pressed) {
      return false;
    }
    if (this->localization_required != other.localization_required) {
      return false;
    }
    if (this->scan_age_sec != other.scan_age_sec) {
      return false;
    }
    if (this->odom_age_sec != other.odom_age_sec) {
      return false;
    }
    if (this->battery_age_sec != other.battery_age_sec) {
      return false;
    }
    if (this->localization_age_sec != other.localization_age_sec) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const SafetyStatus_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct SafetyStatus_

// alias to use template instance with default allocator
using SafetyStatus =
  warehouse_robot_interfaces::msg::SafetyStatus_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SAFETY_STATUS__STRUCT_HPP_
