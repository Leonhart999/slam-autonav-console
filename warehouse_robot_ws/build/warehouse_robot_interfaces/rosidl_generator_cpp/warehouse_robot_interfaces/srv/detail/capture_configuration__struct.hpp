// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:srv/CaptureConfiguration.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Request __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Request __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct CaptureConfiguration_Request_
{
  using Type = CaptureConfiguration_Request_<ContainerAllocator>;

  explicit CaptureConfiguration_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->reason = "";
      this->output_dir = "";
    }
  }

  explicit CaptureConfiguration_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : reason(_alloc),
    output_dir(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->reason = "";
      this->output_dir = "";
    }
  }

  // field types and members
  using _reason_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _reason_type reason;
  using _output_dir_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _output_dir_type output_dir;

  // setters for named parameter idiom
  Type & set__reason(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->reason = _arg;
    return *this;
  }
  Type & set__output_dir(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->output_dir = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const CaptureConfiguration_Request_ & other) const
  {
    if (this->reason != other.reason) {
      return false;
    }
    if (this->output_dir != other.output_dir) {
      return false;
    }
    return true;
  }
  bool operator!=(const CaptureConfiguration_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct CaptureConfiguration_Request_

// alias to use template instance with default allocator
using CaptureConfiguration_Request =
  warehouse_robot_interfaces::srv::CaptureConfiguration_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Response __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Response __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct CaptureConfiguration_Response_
{
  using Type = CaptureConfiguration_Response_<ContainerAllocator>;

  explicit CaptureConfiguration_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
      this->snapshot_id = "";
      this->snapshot_path = "";
      this->configuration_checksum = "";
      this->message = "";
    }
  }

  explicit CaptureConfiguration_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : snapshot_id(_alloc),
    snapshot_path(_alloc),
    configuration_checksum(_alloc),
    message(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
      this->snapshot_id = "";
      this->snapshot_path = "";
      this->configuration_checksum = "";
      this->message = "";
    }
  }

  // field types and members
  using _success_type =
    bool;
  _success_type success;
  using _snapshot_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _snapshot_id_type snapshot_id;
  using _snapshot_path_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _snapshot_path_type snapshot_path;
  using _configuration_checksum_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _configuration_checksum_type configuration_checksum;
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
  Type & set__snapshot_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->snapshot_id = _arg;
    return *this;
  }
  Type & set__snapshot_path(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->snapshot_path = _arg;
    return *this;
  }
  Type & set__configuration_checksum(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->configuration_checksum = _arg;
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
    warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__CaptureConfiguration_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const CaptureConfiguration_Response_ & other) const
  {
    if (this->success != other.success) {
      return false;
    }
    if (this->snapshot_id != other.snapshot_id) {
      return false;
    }
    if (this->snapshot_path != other.snapshot_path) {
      return false;
    }
    if (this->configuration_checksum != other.configuration_checksum) {
      return false;
    }
    if (this->message != other.message) {
      return false;
    }
    return true;
  }
  bool operator!=(const CaptureConfiguration_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct CaptureConfiguration_Response_

// alias to use template instance with default allocator
using CaptureConfiguration_Response =
  warehouse_robot_interfaces::srv::CaptureConfiguration_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces

namespace warehouse_robot_interfaces
{

namespace srv
{

struct CaptureConfiguration
{
  using Request = warehouse_robot_interfaces::srv::CaptureConfiguration_Request;
  using Response = warehouse_robot_interfaces::srv::CaptureConfiguration_Response;
};

}  // namespace srv

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CAPTURE_CONFIGURATION__STRUCT_HPP_
