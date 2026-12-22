// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:srv/ControlTraining.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Request __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Request __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ControlTraining_Request_
{
  using Type = ControlTraining_Request_<ContainerAllocator>;

  explicit ControlTraining_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->experiment_id = "";
      this->command = 0;
      this->student_id = "";
      this->class_batch = "";
      this->evidence_json = "";
      this->output_dir = "";
    }
  }

  explicit ControlTraining_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : experiment_id(_alloc),
    student_id(_alloc),
    class_batch(_alloc),
    evidence_json(_alloc),
    output_dir(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->experiment_id = "";
      this->command = 0;
      this->student_id = "";
      this->class_batch = "";
      this->evidence_json = "";
      this->output_dir = "";
    }
  }

  // field types and members
  using _experiment_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _experiment_id_type experiment_id;
  using _command_type =
    uint8_t;
  _command_type command;
  using _student_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _student_id_type student_id;
  using _class_batch_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _class_batch_type class_batch;
  using _evidence_json_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _evidence_json_type evidence_json;
  using _output_dir_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _output_dir_type output_dir;

  // setters for named parameter idiom
  Type & set__experiment_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->experiment_id = _arg;
    return *this;
  }
  Type & set__command(
    const uint8_t & _arg)
  {
    this->command = _arg;
    return *this;
  }
  Type & set__student_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->student_id = _arg;
    return *this;
  }
  Type & set__class_batch(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->class_batch = _arg;
    return *this;
  }
  Type & set__evidence_json(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->evidence_json = _arg;
    return *this;
  }
  Type & set__output_dir(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->output_dir = _arg;
    return *this;
  }

  // constant declarations
  static constexpr uint8_t START =
    1u;
  static constexpr uint8_t COMPLETE_STEP =
    2u;
  static constexpr uint8_t EVALUATE =
    3u;
  static constexpr uint8_t RESET =
    4u;

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Request
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ControlTraining_Request_ & other) const
  {
    if (this->experiment_id != other.experiment_id) {
      return false;
    }
    if (this->command != other.command) {
      return false;
    }
    if (this->student_id != other.student_id) {
      return false;
    }
    if (this->class_batch != other.class_batch) {
      return false;
    }
    if (this->evidence_json != other.evidence_json) {
      return false;
    }
    if (this->output_dir != other.output_dir) {
      return false;
    }
    return true;
  }
  bool operator!=(const ControlTraining_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ControlTraining_Request_

// alias to use template instance with default allocator
using ControlTraining_Request =
  warehouse_robot_interfaces::srv::ControlTraining_Request_<std::allocator<void>>;

// constant definitions
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ControlTraining_Request_<ContainerAllocator>::START;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ControlTraining_Request_<ContainerAllocator>::COMPLETE_STEP;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ControlTraining_Request_<ContainerAllocator>::EVALUATE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ControlTraining_Request_<ContainerAllocator>::RESET;
#endif  // __cplusplus < 201703L

}  // namespace srv

}  // namespace warehouse_robot_interfaces


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Response __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Response __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ControlTraining_Response_
{
  using Type = ControlTraining_Response_<ContainerAllocator>;

  explicit ControlTraining_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
      this->state = 0;
      this->score = 0.0f;
      this->result_path = "";
      this->message = "";
    }
  }

  explicit ControlTraining_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : result_path(_alloc),
    message(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
      this->state = 0;
      this->score = 0.0f;
      this->result_path = "";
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
  using _score_type =
    float;
  _score_type score;
  using _result_path_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _result_path_type result_path;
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
  Type & set__score(
    const float & _arg)
  {
    this->score = _arg;
    return *this;
  }
  Type & set__result_path(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->result_path = _arg;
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
    warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__srv__ControlTraining_Response
    std::shared_ptr<warehouse_robot_interfaces::srv::ControlTraining_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ControlTraining_Response_ & other) const
  {
    if (this->accepted != other.accepted) {
      return false;
    }
    if (this->state != other.state) {
      return false;
    }
    if (this->score != other.score) {
      return false;
    }
    if (this->result_path != other.result_path) {
      return false;
    }
    if (this->message != other.message) {
      return false;
    }
    return true;
  }
  bool operator!=(const ControlTraining_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ControlTraining_Response_

// alias to use template instance with default allocator
using ControlTraining_Response =
  warehouse_robot_interfaces::srv::ControlTraining_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace warehouse_robot_interfaces

namespace warehouse_robot_interfaces
{

namespace srv
{

struct ControlTraining
{
  using Request = warehouse_robot_interfaces::srv::ControlTraining_Request;
  using Response = warehouse_robot_interfaces::srv::ControlTraining_Response;
};

}  // namespace srv

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__SRV__DETAIL__CONTROL_TRAINING__STRUCT_HPP_
