// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/FaultState.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__msg__FaultState __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__FaultState __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct FaultState_
{
  using Type = FaultState_<ContainerAllocator>;

  explicit FaultState_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->fault_type = "";
      this->value = 0.0;
      this->active = false;
    }
  }

  explicit FaultState_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : fault_type(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->fault_type = "";
      this->value = 0.0;
      this->active = false;
    }
  }

  // field types and members
  using _fault_type_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _fault_type_type fault_type;
  using _value_type =
    double;
  _value_type value;
  using _active_type =
    bool;
  _active_type active;

  // setters for named parameter idiom
  Type & set__fault_type(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->fault_type = _arg;
    return *this;
  }
  Type & set__value(
    const double & _arg)
  {
    this->value = _arg;
    return *this;
  }
  Type & set__active(
    const bool & _arg)
  {
    this->active = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__FaultState
    std::shared_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__FaultState
    std::shared_ptr<warehouse_robot_interfaces::msg::FaultState_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const FaultState_ & other) const
  {
    if (this->fault_type != other.fault_type) {
      return false;
    }
    if (this->value != other.value) {
      return false;
    }
    if (this->active != other.active) {
      return false;
    }
    return true;
  }
  bool operator!=(const FaultState_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct FaultState_

// alias to use template instance with default allocator
using FaultState =
  warehouse_robot_interfaces::msg::FaultState_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__FAULT_STATE__STRUCT_HPP_
