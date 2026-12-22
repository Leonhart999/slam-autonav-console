// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from warehouse_robot_interfaces:msg/ConfigurationSnapshot.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__STRUCT_HPP_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__STRUCT_HPP_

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
# define DEPRECATED__warehouse_robot_interfaces__msg__ConfigurationSnapshot __attribute__((deprecated))
#else
# define DEPRECATED__warehouse_robot_interfaces__msg__ConfigurationSnapshot __declspec(deprecated)
#endif

namespace warehouse_robot_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct ConfigurationSnapshot_
{
  using Type = ConfigurationSnapshot_<ContainerAllocator>;

  explicit ConfigurationSnapshot_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : stamp(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->snapshot_id = "";
      this->schema_version = "";
      this->software_version = "";
      this->git_commit = "";
      this->run_mode = "";
      this->profile_name = "";
      this->map_id = "";
      this->map_checksum = "";
      this->configuration_checksum = "";
      this->snapshot_path = "";
    }
  }

  explicit ConfigurationSnapshot_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : snapshot_id(_alloc),
    schema_version(_alloc),
    software_version(_alloc),
    git_commit(_alloc),
    run_mode(_alloc),
    profile_name(_alloc),
    map_id(_alloc),
    map_checksum(_alloc),
    configuration_checksum(_alloc),
    snapshot_path(_alloc),
    stamp(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->snapshot_id = "";
      this->schema_version = "";
      this->software_version = "";
      this->git_commit = "";
      this->run_mode = "";
      this->profile_name = "";
      this->map_id = "";
      this->map_checksum = "";
      this->configuration_checksum = "";
      this->snapshot_path = "";
    }
  }

  // field types and members
  using _snapshot_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _snapshot_id_type snapshot_id;
  using _schema_version_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _schema_version_type schema_version;
  using _software_version_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _software_version_type software_version;
  using _git_commit_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _git_commit_type git_commit;
  using _run_mode_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _run_mode_type run_mode;
  using _profile_name_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _profile_name_type profile_name;
  using _map_id_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _map_id_type map_id;
  using _map_checksum_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _map_checksum_type map_checksum;
  using _configuration_checksum_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _configuration_checksum_type configuration_checksum;
  using _snapshot_path_type =
    std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>>;
  _snapshot_path_type snapshot_path;
  using _stamp_type =
    builtin_interfaces::msg::Time_<ContainerAllocator>;
  _stamp_type stamp;

  // setters for named parameter idiom
  Type & set__snapshot_id(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->snapshot_id = _arg;
    return *this;
  }
  Type & set__schema_version(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->schema_version = _arg;
    return *this;
  }
  Type & set__software_version(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->software_version = _arg;
    return *this;
  }
  Type & set__git_commit(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->git_commit = _arg;
    return *this;
  }
  Type & set__run_mode(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->run_mode = _arg;
    return *this;
  }
  Type & set__profile_name(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->profile_name = _arg;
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
  Type & set__configuration_checksum(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->configuration_checksum = _arg;
    return *this;
  }
  Type & set__snapshot_path(
    const std::basic_string<char, std::char_traits<char>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<char>> & _arg)
  {
    this->snapshot_path = _arg;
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
    warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator> *;
  using ConstRawPtr =
    const warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__warehouse_robot_interfaces__msg__ConfigurationSnapshot
    std::shared_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__warehouse_robot_interfaces__msg__ConfigurationSnapshot
    std::shared_ptr<warehouse_robot_interfaces::msg::ConfigurationSnapshot_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ConfigurationSnapshot_ & other) const
  {
    if (this->snapshot_id != other.snapshot_id) {
      return false;
    }
    if (this->schema_version != other.schema_version) {
      return false;
    }
    if (this->software_version != other.software_version) {
      return false;
    }
    if (this->git_commit != other.git_commit) {
      return false;
    }
    if (this->run_mode != other.run_mode) {
      return false;
    }
    if (this->profile_name != other.profile_name) {
      return false;
    }
    if (this->map_id != other.map_id) {
      return false;
    }
    if (this->map_checksum != other.map_checksum) {
      return false;
    }
    if (this->configuration_checksum != other.configuration_checksum) {
      return false;
    }
    if (this->snapshot_path != other.snapshot_path) {
      return false;
    }
    if (this->stamp != other.stamp) {
      return false;
    }
    return true;
  }
  bool operator!=(const ConfigurationSnapshot_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ConfigurationSnapshot_

// alias to use template instance with default allocator
using ConfigurationSnapshot =
  warehouse_robot_interfaces::msg::ConfigurationSnapshot_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace warehouse_robot_interfaces

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__CONFIGURATION_SNAPSHOT__STRUCT_HPP_
