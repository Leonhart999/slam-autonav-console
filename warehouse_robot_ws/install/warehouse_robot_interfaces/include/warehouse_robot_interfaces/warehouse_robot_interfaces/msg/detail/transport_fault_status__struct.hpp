// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/TransportFaultStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__STRUCT_HPP_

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
# define DEPRECATED__warehouse_robot_interfaces__msg__TransportFaultStatus __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__TransportFaultStatus __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct TransportFaultStatus_
{
  using Type = TransportFaultStatus_<ContainerAllocator>;

  explicit TransportFaultStatus_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->target = "";
      this->fault_type = "";
      this->active = false;
      this->value = 0.0;
      this->duration_sec = 0.0;
      this->remaining_sec = 0.0;
      this->seed = 0ull;
      this->received_count = 0ull;
      this->forwarded_count = 0ull;
      this->dropped_count = 0ull;
      this->duplicated_count = 0ull;
    }
  }

  explicit TransportFaultStatus_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : target(_alloc),
    fault_type(_alloc),
    stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->target = "";
      this->fault_type = "";
      this->active = false;
      this->value = 0.0;
      this->duration_sec = 0.0;
      this->remaining_sec = 0.0;
      this->seed = 0ull;
      this->received_count = 0ull;
      this->forwarded_count = 0ull;
      this->dropped_count = 0ull;
      this->duplicated_count = 0ull;
    }
  }

  // field types and members
  using _target_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _target_type target;
  using _fault_type_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _fault_type_type fault_type;
  using _active_type =
    bool;
  _active_type active;
  using _value_type =
    double;
  _value_type value;
  using _duration_sec_type =
    double;
  _duration_sec_type duration_sec;
  using _remaining_sec_type =
    double;
  _remaining_sec_type remaining_sec;
  using _seed_type =
    uint64_t;
  _seed_type seed;
  using _received_count_type =
    uint64_t;
  _received_count_type received_count;
  using _forwarded_count_type =
    uint64_t;
  _forwarded_count_type forwarded_count;
  using _dropped_count_type =
    uint64_t;
  _dropped_count_type dropped_count;
  using _duplicated_count_type =
    uint64_t;
  _duplicated_count_type duplicated_count;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__target(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->target = _arg;
    return *this;
  }
  Type & set__fault_type(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->fault_type = _arg;
    return *this;
  }
  Type & set__active(
    const bool & _arg)
  {
    this->active = _arg;
    return *this;
  }
  Type & set__value(
    const double & _arg)
  {
    this->value = _arg;
    return *this;
  }
  Type & set__duration_sec(
    const double & _arg)
  {
    this->duration_sec = _arg;
    return *this;
  }
  Type & set__remaining_sec(
    const double & _arg)
  {
    this->remaining_sec = _arg;
    return *this;
  }
  Type & set__seed(
    const uint64_t & _arg)
  {
    this->seed = _arg;
    return *this;
  }
  Type & set__received_count(
    const uint64_t & _arg)
  {
    this->received_count = _arg;
    return *this;
  }
  Type & set__forwarded_count(
    const uint64_t & _arg)
  {
    this->forwarded_count = _arg;
    return *this;
  }
  Type & set__dropped_count(
    const uint64_t & _arg)
  {
    this->dropped_count = _arg;
    return *this;
  }
  Type & set__duplicated_count(
    const uint64_t & _arg)
  {
    this->duplicated_count = _arg;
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
    warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__TransportFaultStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__TransportFaultStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::TransportFaultStatus_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const TransportFaultStatus_ & other) const
  {
    if (this->target != other.target) {
      return false;
    }
    if (this->fault_type != other.fault_type) {
      return false;
    }
    if (this->active != other.active) {
      return false;
    }
    if (this->value != other.value) {
      return false;
    }
    if (this->duration_sec != other.duration_sec) {
      return false;
    }
    if (this->remaining_sec != other.remaining_sec) {
      return false;
    }
    if (this->seed != other.seed) {
      return false;
    }
    if (this->received_count != other.received_count) {
      return false;
    }
    if (this->forwarded_count != other.forwarded_count) {
      return false;
    }
    if (this->dropped_count != other.dropped_count) {
      return false;
    }
    if (this->duplicated_count != other.duplicated_count) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const TransportFaultStatus_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct TransportFaultStatus_

// alias to use template instance with default allocator
using TransportFaultStatus =
  warehouse_robot_interfaces::msg::TransportFaultStatus_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRANSPORT_FAULT_STATUS__STRUCT_HPP_
