// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/LocalizationStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__STRUCT_HPP_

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
# define DEPRECATED__warehouse_robot_interfaces__msg__LocalizationStatus __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__LocalizationStatus __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct LocalizationStatus_
{
  using Type = LocalizationStatus_<ContainerAllocator>;

  explicit LocalizationStatus_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->localized = false;
      this->state = 0;
      this->state_label = "";
      this->position_variance = 0.0;
      this->yaw_variance = 0.0;
      this->data_age_sec = 0.0;
      this->map_id = "";
      this->map_checksum = "";
    }
  }

  explicit LocalizationStatus_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : state_label(_alloc),
    map_id(_alloc),
    map_checksum(_alloc),
    stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->localized = false;
      this->state = 0;
      this->state_label = "";
      this->position_variance = 0.0;
      this->yaw_variance = 0.0;
      this->data_age_sec = 0.0;
      this->map_id = "";
      this->map_checksum = "";
    }
  }

  // field types and members
  using _localized_type =
    bool;
  _localized_type localized;
  using _state_type =
    uint8_t;
  _state_type state;
  using _state_label_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _state_label_type state_label;
  using _position_variance_type =
    double;
  _position_variance_type position_variance;
  using _yaw_variance_type =
    double;
  _yaw_variance_type yaw_variance;
  using _data_age_sec_type =
    double;
  _data_age_sec_type data_age_sec;
  using _map_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _map_id_type map_id;
  using _map_checksum_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _map_checksum_type map_checksum;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__localized(
    const bool & _arg)
  {
    this->localized = _arg;
    return *this;
  }
  Type & set__state(
    const uint8_t & _arg)
  {
    this->state = _arg;
    return *this;
  }
  Type & set__state_label(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->state_label = _arg;
    return *this;
  }
  Type & set__position_variance(
    const double & _arg)
  {
    this->position_variance = _arg;
    return *this;
  }
  Type & set__yaw_variance(
    const double & _arg)
  {
    this->yaw_variance = _arg;
    return *this;
  }
  Type & set__data_age_sec(
    const double & _arg)
  {
    this->data_age_sec = _arg;
    return *this;
  }
  Type & set__map_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->map_id = _arg;
    return *this;
  }
  Type & set__map_checksum(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->map_checksum = _arg;
    return *this;
  }
  Type & set__stamp(
    const builtin_interfaces::msg::Time_<ContainerAllocator> & _arg)
  {
    this->stamp = _arg;
    return *this;
  }

  // constant declarations
  static constexpr uint8_t STATE_UNINITIALIZED =
    0u;
  static constexpr uint8_t STATE_INITIALIZING =
    1u;
  static constexpr uint8_t STATE_LOCALIZED =
    2u;
  static constexpr uint8_t STATE_STALE =
    3u;
  static constexpr uint8_t STATE_UNCERTAIN =
    4u;

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__LocalizationStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__LocalizationStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::LocalizationStatus_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const LocalizationStatus_ & other) const
  {
    if (this->localized != other.localized) {
      return false;
    }
    if (this->state != other.state) {
      return false;
    }
    if (this->state_label != other.state_label) {
      return false;
    }
    if (this->position_variance != other.position_variance) {
      return false;
    }
    if (this->yaw_variance != other.yaw_variance) {
      return false;
    }
    if (this->data_age_sec != other.data_age_sec) {
      return false;
    }
    if (this->map_id != other.map_id) {
      return false;
    }
    if (this->map_checksum != other.map_checksum) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const LocalizationStatus_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct LocalizationStatus_

// alias to use template instance with default allocator
using LocalizationStatus =
  warehouse_robot_interfaces::msg::LocalizationStatus_<std::allocator<void>>;

// constant definitions
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t LocalizationStatus_<ContainerAllocator>::STATE_UNINITIALIZED;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t LocalizationStatus_<ContainerAllocator>::STATE_INITIALIZING;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t LocalizationStatus_<ContainerAllocator>::STATE_LOCALIZED;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t LocalizationStatus_<ContainerAllocator>::STATE_STALE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t LocalizationStatus_<ContainerAllocator>::STATE_UNCERTAIN;
#endif  // __cplusplus < 201703L

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__LOCALIZATION_STATUS__STRUCT_HPP_
