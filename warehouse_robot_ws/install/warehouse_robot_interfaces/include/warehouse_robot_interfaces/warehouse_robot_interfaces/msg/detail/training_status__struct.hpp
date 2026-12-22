// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/TrainingStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__STRUCT_HPP_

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
# define DEPRECATED__warehouse_robot_interfaces__msg__TrainingStatus __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__TrainingStatus __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct TrainingStatus_
{
  using Type = TrainingStatus_<ContainerAllocator>;

  explicit TrainingStatus_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->experiment_id = "";
      this->experiment_name = "";
      this->state = 0;
      this->state_label = "";
      this->current_step = "";
      this->progress = 0.0f;
      this->score = 0.0f;
      this->result_path = "";
    }
  }

  explicit TrainingStatus_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : experiment_id(_alloc),
    experiment_name(_alloc),
    state_label(_alloc),
    current_step(_alloc),
    result_path(_alloc),
    stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->experiment_id = "";
      this->experiment_name = "";
      this->state = 0;
      this->state_label = "";
      this->current_step = "";
      this->progress = 0.0f;
      this->score = 0.0f;
      this->result_path = "";
    }
  }

  // field types and members
  using _experiment_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _experiment_id_type experiment_id;
  using _experiment_name_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _experiment_name_type experiment_name;
  using _state_type =
    uint8_t;
  _state_type state;
  using _state_label_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _state_label_type state_label;
  using _current_step_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _current_step_type current_step;
  using _progress_type =
    float;
  _progress_type progress;
  using _score_type =
    float;
  _score_type score;
  using _result_path_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _result_path_type result_path;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__experiment_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->experiment_id = _arg;
    return *this;
  }
  Type & set__experiment_name(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->experiment_name = _arg;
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
  Type & set__current_step(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->current_step = _arg;
    return *this;
  }
  Type & set__progress(
    const float & _arg)
  {
    this->progress = _arg;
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
  Type & set__stamp(
    const builtin_interfaces::msg::Time_<ContainerAllocator> & _arg)
  {
    this->stamp = _arg;
    return *this;
  }

  // constant declarations
  static constexpr uint8_t STATE_IDLE =
    0u;
  static constexpr uint8_t STATE_PREPARING =
    1u;
  static constexpr uint8_t STATE_RUNNING =
    2u;
  static constexpr uint8_t STATE_EVALUATING =
    3u;
  static constexpr uint8_t STATE_PASSED =
    4u;
  static constexpr uint8_t STATE_FAILED =
    5u;

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__TrainingStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__TrainingStatus
    std::shared_ptr<warehouse_robot_interfaces::msg::TrainingStatus_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const TrainingStatus_ & other) const
  {
    if (this->experiment_id != other.experiment_id) {
      return false;
    }
    if (this->experiment_name != other.experiment_name) {
      return false;
    }
    if (this->state != other.state) {
      return false;
    }
    if (this->state_label != other.state_label) {
      return false;
    }
    if (this->current_step != other.current_step) {
      return false;
    }
    if (this->progress != other.progress) {
      return false;
    }
    if (this->score != other.score) {
      return false;
    }
    if (this->result_path != other.result_path) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const TrainingStatus_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct TrainingStatus_

// alias to use template instance with default allocator
using TrainingStatus =
  warehouse_robot_interfaces::msg::TrainingStatus_<std::allocator<void>>;

// constant definitions
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t TrainingStatus_<ContainerAllocator>::STATE_IDLE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t TrainingStatus_<ContainerAllocator>::STATE_PREPARING;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t TrainingStatus_<ContainerAllocator>::STATE_RUNNING;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t TrainingStatus_<ContainerAllocator>::STATE_EVALUATING;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t TrainingStatus_<ContainerAllocator>::STATE_PASSED;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t TrainingStatus_<ContainerAllocator>::STATE_FAILED;
#endif  // __cplusplus < 201703L

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__STRUCT_HPP_
