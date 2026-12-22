// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:srv/ApplyTransportFault.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_TRANSPORT_FAULT__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_TRANSPORT_FAULT__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Request __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Request __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ApplyTransportFault_Request_
{
  using Type = ApplyTransportFault_Request_<ContainerAllocator>;

  explicit ApplyTransportFault_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->target = "";
      this->fault_type = "";
      this->value = 0.0;
      this->duration_sec = 0.0;
      this->seed = 0ull;
    }
  }

  explicit ApplyTransportFault_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : target(_alloc),
    fault_type(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->target = "";
      this->fault_type = "";
      this->value = 0.0;
      this->duration_sec = 0.0;
      this->seed = 0ull;
    }
  }

  // field types and members
  using _target_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _target_type target;
  using _fault_type_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _fault_type_type fault_type;
  using _value_type =
    double;
  _value_type value;
  using _duration_sec_type =
    double;
  _duration_sec_type duration_sec;
  using _seed_type =
    uint64_t;
  _seed_type seed;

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
  Type & set__seed(
    const uint64_t & _arg)
  {
    this->seed = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ApplyTransportFault_Request_ & other) const
  {
    if (this->target != other.target) {
      return false;
    }
    if (this->fault_type != other.fault_type) {
      return false;
    }
    if (this->value != other.value) {
      return false;
    }
    if (this->duration_sec != other.duration_sec) {
      return false;
    }
    if (this->seed != other.seed) {
      return false;
    }
    return true;
  }
  bool operator!=(const ApplyTransportFault_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ApplyTransportFault_Request_

// alias to use template instance with default allocator
using ApplyTransportFault_Request =
  warehouse_robot_interfaces::srv::ApplyTransportFault_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Response __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Response __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ApplyTransportFault_Response_
{
  using Type = ApplyTransportFault_Response_<ContainerAllocator>;

  explicit ApplyTransportFault_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
      this->message = "";
    }
  }

  explicit ApplyTransportFault_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : message(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
      this->message = "";
    }
  }

  // field types and members
  using _accepted_type =
    bool;
  _accepted_type accepted;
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
  Type & set__message(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->message = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ApplyTransportFault_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ApplyTransportFault_Response_ & other) const
  {
    if (this->accepted != other.accepted) {
      return false;
    }
    if (this->message != other.message) {
      return false;
    }
    return true;
  }
  bool operator!=(const ApplyTransportFault_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ApplyTransportFault_Response_

// alias to use template instance with default allocator
using ApplyTransportFault_Response =
  warehouse_robot_interfaces::srv::ApplyTransportFault_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces

namespace warehouse_robot_interfaces
{

namespace srv
{

struct ApplyTransportFault
{
  using Request = warehouse_robot_interfaces::srv::ApplyTransportFault_Request;
  using Response = warehouse_robot_interfaces::srv::ApplyTransportFault_Response;
};

}  // namespace srv

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__APPLY_TRANSPORT_FAULT__STRUCT_HPP_
