// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:srv/ResetSafety.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_SAFETY__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_SAFETY__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Request __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Request __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ResetSafety_Request_
{
  using Type = ResetSafety_Request_<ContainerAllocator>;

  explicit ResetSafety_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->structure_needs_at_least_one_member = 0;
    }
  }

  explicit ResetSafety_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->structure_needs_at_least_one_member = 0;
    }
  }

  // field types and members
  using _structure_needs_at_least_one_member_type =
    uint8_t;
  _structure_needs_at_least_one_member_type structure_needs_at_least_one_member;


  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ResetSafety_Request_ & other) const
  {
    if (this->structure_needs_at_least_one_member != other.structure_needs_at_least_one_member) {
      return false;
    }
    return true;
  }
  bool operator!=(const ResetSafety_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ResetSafety_Request_

// alias to use template instance with default allocator
using ResetSafety_Request =
  warehouse_robot_interfaces::srv::ResetSafety_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Response __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Response __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ResetSafety_Response_
{
  using Type = ResetSafety_Response_<ContainerAllocator>;

  explicit ResetSafety_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
      this->message = "";
    }
  }

  explicit ResetSafety_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : message(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
      this->message = "";
    }
  }

  // field types and members
  using _success_type =
    bool;
  _success_type success;
  using _message_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _message_type message;

  // setters for named parameter idiom
  Type & set__success(
    const bool & _arg)
  {
    this->success = _arg;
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
    warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ResetSafety_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ResetSafety_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ResetSafety_Response_ & other) const
  {
    if (this->success != other.success) {
      return false;
    }
    if (this->message != other.message) {
      return false;
    }
    return true;
  }
  bool operator!=(const ResetSafety_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ResetSafety_Response_

// alias to use template instance with default allocator
using ResetSafety_Response =
  warehouse_robot_interfaces::srv::ResetSafety_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces

namespace warehouse_robot_interfaces
{

namespace srv
{

struct ResetSafety
{
  using Request = warehouse_robot_interfaces::srv::ResetSafety_Request;
  using Response = warehouse_robot_interfaces::srv::ResetSafety_Response;
};

}  // namespace srv

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__RESET_SAFETY__STRUCT_HPP_
