// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/MissionMetrics.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__STRUCT_HPP_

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
# define DEPRECATED__warehouse_robot_interfaces__msg__MissionMetrics __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__MissionMetrics __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct MissionMetrics_
{
  using Type = MissionMetrics_<ContainerAllocator>;

  explicit MissionMetrics_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->mission_id = "";
      this->final_state = "";
      this->error_code = 0;
      this->duration_sec = 0.0;
      this->distance_m = 0.0;
      this->safety_event_count = 0ul;
      this->retry_count = 0ul;
      this->scenario_name = "";
      this->map_id = "";
      this->map_checksum = "";
      this->configuration_id = "";
      this->configuration_checksum = "";
      this->run_mode = "";
      this->hardware_profile = "";
      this->recovery_count = 0ul;
      this->fault_seed = 0ull;
      this->transport_dropped_count = 0ull;
    }
  }

  explicit MissionMetrics_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : mission_id(_alloc),
    final_state(_alloc),
    scenario_name(_alloc),
    map_id(_alloc),
    map_checksum(_alloc),
    configuration_id(_alloc),
    configuration_checksum(_alloc),
    run_mode(_alloc),
    hardware_profile(_alloc),
    stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->mission_id = "";
      this->final_state = "";
      this->error_code = 0;
      this->duration_sec = 0.0;
      this->distance_m = 0.0;
      this->safety_event_count = 0ul;
      this->retry_count = 0ul;
      this->scenario_name = "";
      this->map_id = "";
      this->map_checksum = "";
      this->configuration_id = "";
      this->configuration_checksum = "";
      this->run_mode = "";
      this->hardware_profile = "";
      this->recovery_count = 0ul;
      this->fault_seed = 0ull;
      this->transport_dropped_count = 0ull;
    }
  }

  // field types and members
  using _mission_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _mission_id_type mission_id;
  using _final_state_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _final_state_type final_state;
  using _error_code_type =
    uint16_t;
  _error_code_type error_code;
  using _duration_sec_type =
    double;
  _duration_sec_type duration_sec;
  using _distance_m_type =
    double;
  _distance_m_type distance_m;
  using _safety_event_count_type =
    uint32_t;
  _safety_event_count_type safety_event_count;
  using _retry_count_type =
    uint32_t;
  _retry_count_type retry_count;
  using _scenario_name_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _scenario_name_type scenario_name;
  using _map_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _map_id_type map_id;
  using _map_checksum_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _map_checksum_type map_checksum;
  using _configuration_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _configuration_id_type configuration_id;
  using _configuration_checksum_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _configuration_checksum_type configuration_checksum;
  using _run_mode_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _run_mode_type run_mode;
  using _hardware_profile_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _hardware_profile_type hardware_profile;
  using _recovery_count_type =
    uint32_t;
  _recovery_count_type recovery_count;
  using _fault_seed_type =
    uint64_t;
  _fault_seed_type fault_seed;
  using _transport_dropped_count_type =
    uint64_t;
  _transport_dropped_count_type transport_dropped_count;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__mission_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->mission_id = _arg;
    return *this;
  }
  Type & set__final_state(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->final_state = _arg;
    return *this;
  }
  Type & set__error_code(
    const uint16_t & _arg)
  {
    this->error_code = _arg;
    return *this;
  }
  Type & set__duration_sec(
    const double & _arg)
  {
    this->duration_sec = _arg;
    return *this;
  }
  Type & set__distance_m(
    const double & _arg)
  {
    this->distance_m = _arg;
    return *this;
  }
  Type & set__safety_event_count(
    const uint32_t & _arg)
  {
    this->safety_event_count = _arg;
    return *this;
  }
  Type & set__retry_count(
    const uint32_t & _arg)
  {
    this->retry_count = _arg;
    return *this;
  }
  Type & set__scenario_name(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->scenario_name = _arg;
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
  Type & set__configuration_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->configuration_id = _arg;
    return *this;
  }
  Type & set__configuration_checksum(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->configuration_checksum = _arg;
    return *this;
  }
  Type & set__run_mode(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->run_mode = _arg;
    return *this;
  }
  Type & set__hardware_profile(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->hardware_profile = _arg;
    return *this;
  }
  Type & set__recovery_count(
    const uint32_t & _arg)
  {
    this->recovery_count = _arg;
    return *this;
  }
  Type & set__fault_seed(
    const uint64_t & _arg)
  {
    this->fault_seed = _arg;
    return *this;
  }
  Type & set__transport_dropped_count(
    const uint64_t & _arg)
  {
    this->transport_dropped_count = _arg;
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
    warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__MissionMetrics
    std::shared_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__MissionMetrics
    std::shared_ptr<warehouse_robot_interfaces::msg::MissionMetrics_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const MissionMetrics_ & other) const
  {
    if (this->mission_id != other.mission_id) {
      return false;
    }
    if (this->final_state != other.final_state) {
      return false;
    }
    if (this->error_code != other.error_code) {
      return false;
    }
    if (this->duration_sec != other.duration_sec) {
      return false;
    }
    if (this->distance_m != other.distance_m) {
      return false;
    }
    if (this->safety_event_count != other.safety_event_count) {
      return false;
    }
    if (this->retry_count != other.retry_count) {
      return false;
    }
    if (this->scenario_name != other.scenario_name) {
      return false;
    }
    if (this->map_id != other.map_id) {
      return false;
    }
    if (this->map_checksum != other.map_checksum) {
      return false;
    }
    if (this->configuration_id != other.configuration_id) {
      return false;
    }
    if (this->configuration_checksum != other.configuration_checksum) {
      return false;
    }
    if (this->run_mode != other.run_mode) {
      return false;
    }
    if (this->hardware_profile != other.hardware_profile) {
      return false;
    }
    if (this->recovery_count != other.recovery_count) {
      return false;
    }
    if (this->fault_seed != other.fault_seed) {
      return false;
    }
    if (this->transport_dropped_count != other.transport_dropped_count) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const MissionMetrics_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct MissionMetrics_

// alias to use template instance with default allocator
using MissionMetrics =
  warehouse_robot_interfaces::msg::MissionMetrics_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__MISSION_METRICS__STRUCT_HPP_
