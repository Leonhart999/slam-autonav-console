// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/SystemMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__STRUCT_HPP_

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
# define DEPRECATED__warehouse_robot_interfaces__msg__SystemMetrics __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__SystemMetrics __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct SystemMetrics_
{
  using Type = SystemMetrics_<ContainerAllocator>;

  explicit SystemMetrics_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->node_name = "";
      this->process_cpu_sec = 0.0;
      this->resident_memory_mib = 0.0;
      this->publish_frequency_hz = 0.0;
    }
  }

  explicit SystemMetrics_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : node_name(_alloc),
    stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->node_name = "";
      this->process_cpu_sec = 0.0;
      this->resident_memory_mib = 0.0;
      this->publish_frequency_hz = 0.0;
    }
  }

  // field types and members
  using _node_name_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _node_name_type node_name;
  using _process_cpu_sec_type =
    double;
  _process_cpu_sec_type process_cpu_sec;
  using _resident_memory_mib_type =
    double;
  _resident_memory_mib_type resident_memory_mib;
  using _publish_frequency_hz_type =
    double;
  _publish_frequency_hz_type publish_frequency_hz;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__node_name(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->node_name = _arg;
    return *this;
  }
  Type & set__process_cpu_sec(
    const double & _arg)
  {
    this->process_cpu_sec = _arg;
    return *this;
  }
  Type & set__resident_memory_mib(
    const double & _arg)
  {
    this->resident_memory_mib = _arg;
    return *this;
  }
  Type & set__publish_frequency_hz(
    const double & _arg)
  {
    this->publish_frequency_hz = _arg;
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
    warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__SystemMetrics
    std::shared_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__SystemMetrics
    std::shared_ptr<warehouse_robot_interfaces::msg::SystemMetrics_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const SystemMetrics_ & other) const
  {
    if (this->node_name != other.node_name) {
      return false;
    }
    if (this->process_cpu_sec != other.process_cpu_sec) {
      return false;
    }
    if (this->resident_memory_mib != other.resident_memory_mib) {
      return false;
    }
    if (this->publish_frequency_hz != other.publish_frequency_hz) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const SystemMetrics_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct SystemMetrics_

// alias to use template instance with default allocator
using SystemMetrics =
  warehouse_robot_interfaces::msg::SystemMetrics_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__SYSTEM_METRICS__STRUCT_HPP_
