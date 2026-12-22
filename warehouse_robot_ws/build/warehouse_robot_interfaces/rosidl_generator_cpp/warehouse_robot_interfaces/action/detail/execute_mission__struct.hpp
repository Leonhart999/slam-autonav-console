// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:action/ExecuteMission.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'pickup'
// Member 'dropoff'
// Member 'charger'
#include "geometry_msgs/msg/detail/pose2_d__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Goal __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Goal __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_Goal_
{
  using Type = ExecuteMission_Goal_<ContainerAllocator>;

  explicit ExecuteMission_Goal_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : pickup(_init),
    dropoff(_init),
    charger(_init)
  {
    (void)_init;
  }

  explicit ExecuteMission_Goal_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : pickup(_alloc, _init),
    dropoff(_alloc, _init),
    charger(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _pickup_type =
    geometry_msgs::msg::Pose2D_<ContainerAllocator>;
  _pickup_type pickup;
  using _dropoff_type =
    geometry_msgs::msg::Pose2D_<ContainerAllocator>;
  _dropoff_type dropoff;
  using _charger_type =
    geometry_msgs::msg::Pose2D_<ContainerAllocator>;
  _charger_type charger;

  // setters for named parameter idiom
  Type & set__pickup(
    const geometry_msgs::msg::Pose2D_<ContainerAllocator> & _arg)
  {
    this->pickup = _arg;
    return *this;
  }
  Type & set__dropoff(
    const geometry_msgs::msg::Pose2D_<ContainerAllocator> & _arg)
  {
    this->dropoff = _arg;
    return *this;
  }
  Type & set__charger(
    const geometry_msgs::msg::Pose2D_<ContainerAllocator> & _arg)
  {
    this->charger = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Goal
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Goal
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_Goal_ & other) const
  {
    if (this->pickup != other.pickup) {
      return false;
    }
    if (this->dropoff != other.dropoff) {
      return false;
    }
    if (this->charger != other.charger) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_Goal_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_Goal_

// alias to use template instance with default allocator
using ExecuteMission_Goal =
  warehouse_robot_interfaces::action::ExecuteMission_Goal_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces


#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Result __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Result __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_Result_
{
  using Type = ExecuteMission_Result_<ContainerAllocator>;

  explicit ExecuteMission_Result_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
      this->final_state = "";
      this->message = "";
    }
  }

  explicit ExecuteMission_Result_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : final_state(_alloc),
    message(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
      this->final_state = "";
      this->message = "";
    }
  }

  // field types and members
  using _success_type =
    bool;
  _success_type success;
  using _final_state_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _final_state_type final_state;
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
  Type & set__final_state(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->final_state = _arg;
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
    warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Result
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Result
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_Result_ & other) const
  {
    if (this->success != other.success) {
      return false;
    }
    if (this->final_state != other.final_state) {
      return false;
    }
    if (this->message != other.message) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_Result_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_Result_

// alias to use template instance with default allocator
using ExecuteMission_Result =
  warehouse_robot_interfaces::action::ExecuteMission_Result_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces


// Include directives for member types
// Member 'current_pose'
// already included above
// #include "geometry_msgs/msg/detail/pose2_d__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Feedback __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Feedback __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_Feedback_
{
  using Type = ExecuteMission_Feedback_<ContainerAllocator>;

  explicit ExecuteMission_Feedback_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : current_pose(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->stage = "";
      this->progress = 0.0f;
    }
  }

  explicit ExecuteMission_Feedback_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stage(_alloc),
    current_pose(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->stage = "";
      this->progress = 0.0f;
    }
  }

  // field types and members
  using _stage_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _stage_type stage;
  using _progress_type =
    float;
  _progress_type progress;
  using _current_pose_type =
    geometry_msgs::msg::Pose2D_<ContainerAllocator>;
  _current_pose_type current_pose;

  // setters for named parameter idiom
  Type & set__stage(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->stage = _arg;
    return *this;
  }
  Type & set__progress(
    const float & _arg)
  {
    this->progress = _arg;
    return *this;
  }
  Type & set__current_pose(
    const geometry_msgs::msg::Pose2D_<ContainerAllocator> & _arg)
  {
    this->current_pose = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Feedback
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_Feedback
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_Feedback_ & other) const
  {
    if (this->stage != other.stage) {
      return false;
    }
    if (this->progress != other.progress) {
      return false;
    }
    if (this->current_pose != other.current_pose) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_Feedback_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_Feedback_

// alias to use template instance with default allocator
using ExecuteMission_Feedback =
  warehouse_robot_interfaces::action::ExecuteMission_Feedback_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces


// Include directives for member types
// Member 'goal_id'
#include "unique_identifier_msgs/msg/detail/uuid__struct.hpp"
// Member 'goal'
#include "warehouse_robot_interfaces/action/detail/execute_mission__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_SendGoal_Request_
{
  using Type = ExecuteMission_SendGoal_Request_<ContainerAllocator>;

  explicit ExecuteMission_SendGoal_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : goal_id(_init),
    goal(_init)
  {
    (void)_init;
  }

  explicit ExecuteMission_SendGoal_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : goal_id(_alloc, _init),
    goal(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _goal_id_type =
    unique_identifier_msgs::msg::UUID_<ContainerAllocator>;
  _goal_id_type goal_id;
  using _goal_type =
    warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator>;
  _goal_type goal;

  // setters for named parameter idiom
  Type & set__goal_id(
    const unique_identifier_msgs::msg::UUID_<ContainerAllocator> & _arg)
  {
    this->goal_id = _arg;
    return *this;
  }
  Type & set__goal(
    const warehouse_robot_interfaces::action::ExecuteMission_Goal_<ContainerAllocator> & _arg)
  {
    this->goal = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_SendGoal_Request_ & other) const
  {
    if (this->goal_id != other.goal_id) {
      return false;
    }
    if (this->goal != other.goal) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_SendGoal_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_SendGoal_Request_

// alias to use template instance with default allocator
using ExecuteMission_SendGoal_Request =
  warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces


// Include directives for member types
// Member 'stamp'
#include "builtin_interfaces/msg/detail/time__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_SendGoal_Response_
{
  using Type = ExecuteMission_SendGoal_Response_<ContainerAllocator>;

  explicit ExecuteMission_SendGoal_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
    }
  }

  explicit ExecuteMission_SendGoal_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->accepted = false;
    }
  }

  // field types and members
  using _accepted_type =
    bool;
  _accepted_type accepted;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__accepted(
    const bool & _arg)
  {
    this->accepted = _arg;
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
    warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_SendGoal_Response_ & other) const
  {
    if (this->accepted != other.accepted) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_SendGoal_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_SendGoal_Response_

// alias to use template instance with default allocator
using ExecuteMission_SendGoal_Response =
  warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace warehouse_robot_interfaces
{

namespace action
{

struct ExecuteMission_SendGoal
{
  using Request = warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Request;
  using Response = warehouse_robot_interfaces::action::ExecuteMission_SendGoal_Response;
};

}  // namespace action

}  // namespace warehouse_robot_interfaces


// Include directives for member types
// Member 'goal_id'
// already included above
// #include "unique_identifier_msgs/msg/detail/uuid__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_GetResult_Request_
{
  using Type = ExecuteMission_GetResult_Request_<ContainerAllocator>;

  explicit ExecuteMission_GetResult_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : goal_id(_init)
  {
    (void)_init;
  }

  explicit ExecuteMission_GetResult_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : goal_id(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _goal_id_type =
    unique_identifier_msgs::msg::UUID_<ContainerAllocator>;
  _goal_id_type goal_id;

  // setters for named parameter idiom
  Type & set__goal_id(
    const unique_identifier_msgs::msg::UUID_<ContainerAllocator> & _arg)
  {
    this->goal_id = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_GetResult_Request_ & other) const
  {
    if (this->goal_id != other.goal_id) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_GetResult_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_GetResult_Request_

// alias to use template instance with default allocator
using ExecuteMission_GetResult_Request =
  warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces


// Include directives for member types
// Member 'result'
// already included above
// #include "warehouse_robot_interfaces/action/detail/execute_mission__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_GetResult_Response_
{
  using Type = ExecuteMission_GetResult_Response_<ContainerAllocator>;

  explicit ExecuteMission_GetResult_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : result(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->status = 0;
    }
  }

  explicit ExecuteMission_GetResult_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : result(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->status = 0;
    }
  }

  // field types and members
  using _status_type =
    int8_t;
  _status_type status;
  using _result_type =
    warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator>;
  _result_type result;

  // setters for named parameter idiom
  Type & set__status(
    const int8_t & _arg)
  {
    this->status = _arg;
    return *this;
  }
  Type & set__result(
    const warehouse_robot_interfaces::action::ExecuteMission_Result_<ContainerAllocator> & _arg)
  {
    this->result = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_GetResult_Response_ & other) const
  {
    if (this->status != other.status) {
      return false;
    }
    if (this->result != other.result) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_GetResult_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_GetResult_Response_

// alias to use template instance with default allocator
using ExecuteMission_GetResult_Response =
  warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces

namespace warehouse_robot_interfaces
{

namespace action
{

struct ExecuteMission_GetResult
{
  using Request = warehouse_robot_interfaces::action::ExecuteMission_GetResult_Request;
  using Response = warehouse_robot_interfaces::action::ExecuteMission_GetResult_Response;
};

}  // namespace action

}  // namespace warehouse_robot_interfaces


// Include directives for member types
// Member 'goal_id'
// already included above
// #include "unique_identifier_msgs/msg/detail/uuid__struct.hpp"
// Member 'feedback'
// already included above
// #include "warehouse_robot_interfaces/action/detail/execute_mission__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace action
{

// message struct
template<class ContainerAllocator>
struct ExecuteMission_FeedbackMessage_
{
  using Type = ExecuteMission_FeedbackMessage_<ContainerAllocator>;

  explicit ExecuteMission_FeedbackMessage_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : goal_id(_init),
    feedback(_init)
  {
    (void)_init;
  }

  explicit ExecuteMission_FeedbackMessage_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : goal_id(_alloc, _init),
    feedback(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _goal_id_type =
    unique_identifier_msgs::msg::UUID_<ContainerAllocator>;
  _goal_id_type goal_id;
  using _feedback_type =
    warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator>;
  _feedback_type feedback;

  // setters for named parameter idiom
  Type & set__goal_id(
    const unique_identifier_msgs::msg::UUID_<ContainerAllocator> & _arg)
  {
    this->goal_id = _arg;
    return *this;
  }
  Type & set__feedback(
    const warehouse_robot_interfaces::action::ExecuteMission_Feedback_<ContainerAllocator> & _arg)
  {
    this->feedback = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage
    std::shared_ptr<warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ExecuteMission_FeedbackMessage_ & other) const
  {
    if (this->goal_id != other.goal_id) {
      return false;
    }
    if (this->feedback != other.feedback) {
      return false;
    }
    return true;
  }
  bool operator!=(const ExecuteMission_FeedbackMessage_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ExecuteMission_FeedbackMessage_

// alias to use template instance with default allocator
using ExecuteMission_FeedbackMessage =
  warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage_<std::allocator<void>>;

// constant definitions

}  // namespace action

}  // namespace warehouse_robot_interfaces

#include "action_msgs/srv/cancel_goal.hpp"
#include "action_msgs/msg/goal_info.hpp"
#include "action_msgs/msg/goal_status_array.hpp"

namespace warehouse_robot_interfaces
{

namespace action
{

struct ExecuteMission
{
  /// The goal message defined in the action definition.
  using Goal = warehouse_robot_interfaces::action::ExecuteMission_Goal;
  /// The result message defined in the action definition.
  using Result = warehouse_robot_interfaces::action::ExecuteMission_Result;
  /// The feedback message defined in the action definition.
  using Feedback = warehouse_robot_interfaces::action::ExecuteMission_Feedback;

  struct Impl
  {
    /// The send_goal service using a wrapped version of the goal message as a request.
    using SendGoalService = warehouse_robot_interfaces::action::ExecuteMission_SendGoal;
    /// The get_result service using a wrapped version of the result message as a response.
    using GetResultService = warehouse_robot_interfaces::action::ExecuteMission_GetResult;
    /// The feedback message with generic fields which wraps the feedback message.
    using FeedbackMessage = warehouse_robot_interfaces::action::ExecuteMission_FeedbackMessage;

    /// The generic service to cancel a goal.
    using CancelGoalService = action_msgs::srv::CancelGoal;
    /// The generic message for the status of a goal.
    using GoalStatusMessage = action_msgs::msg::GoalStatusArray;
  };
};

typedef struct ExecuteMission ExecuteMission;

}  // namespace action

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__ACTION__DETAIL__EXECUTE_MISSION__STRUCT_HPP_
