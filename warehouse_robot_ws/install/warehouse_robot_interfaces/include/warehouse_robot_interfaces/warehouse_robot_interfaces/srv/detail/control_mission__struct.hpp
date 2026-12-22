// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:srv/ControlMission.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Request __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Request __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ControlMission_Request_
{
  using Type = ControlMission_Request_<ContainerAllocator>;

  explicit ControlMission_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->mission_id = "";
      this->command = 0;
    }
  }

  explicit ControlMission_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : mission_id(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->mission_id = "";
      this->command = 0;
    }
  }

  // field types and members
  using _mission_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _mission_id_type mission_id;
  using _command_type =
    uint8_t;
  _command_type command;

  // setters for named parameter idiom
  Type & set__mission_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->mission_id = _arg;
    return *this;
  }
  Type & set__command(
    const uint8_t & _arg)
  {
    this->command = _arg;
    return *this;
  }

  // constant declarations
  static constexpr uint8_t PAUSE =
    1u;
  static constexpr uint8_t RESUME =
    2u;
  static constexpr uint8_t CANCEL =
    3u;

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ControlMission_Request_ & other) const
  {
    if (this->mission_id != other.mission_id) {
      return false;
    }
    if (this->command != other.command) {
      return false;
    }
    return true;
  }
  bool operator!=(const ControlMission_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ControlMission_Request_

// alias to use template instance with default allocator
using ControlMission_Request =
  warehouse_robot_interfaces::srv::ControlMission_Request_<std::allocator<void>>;

// constant definitions
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ControlMission_Request_<ContainerAllocator>::PAUSE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ControlMission_Request_<ContainerAllocator>::RESUME;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ControlMission_Request_<ContainerAllocator>::CANCEL;
#endif  // __cplusplus < 201703L

}  // namespace srv

}  // namespace warehouse_robot_interfaces


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Response __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Response __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ControlMission_Response_
{
  using Type = ControlMission_Response_<ContainerAllocator>;

  explicit ControlMission_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
      this->state = 0;
      this->message = "";
    }
  }

  explicit ControlMission_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : message(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
      this->state = 0;
      this->message = "";
    }
  }

  // field types and members
  using _accepted_type =
    bool;
  _accepted_type accepted;
  using _state_type =
    uint8_t;
  _state_type state;
  using _message_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _message_type message;

  // setters for named parameter idiom
  Type & set__accepted(
    const bool & _arg)
  {
    this->accepted = _arg;
    return *this;
  }
  Type & set__state(
    const uint8_t & _arg)
  {
    this->state = _arg;
    return *this;
  }
  Type & set__message(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->message = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlMission_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlMission_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ControlMission_Response_ & other) const
  {
    if (this->accepted != other.accepted) {
      return false;
    }
    if (this->state != other.state) {
      return false;
    }
    if (this->message != other.message) {
      return false;
    }
    return true;
  }
  bool operator!=(const ControlMission_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ControlMission_Response_

// alias to use template instance with default allocator
using ControlMission_Response =
  warehouse_robot_interfaces::srv::ControlMission_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces

namespace warehouse_robot_interfaces
{

namespace srv
{

struct ControlMission
{
  using Request = warehouse_robot_interfaces::srv::ControlMission_Request;
  using Response = warehouse_robot_interfaces::srv::ControlMission_Response;
};

}  // namespace srv

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_MISSION__STRUCT_HPP_
