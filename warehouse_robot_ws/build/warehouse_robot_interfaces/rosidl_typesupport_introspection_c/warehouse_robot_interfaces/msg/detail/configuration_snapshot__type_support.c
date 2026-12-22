// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from warehouse_robot_interfaces:msg/ConfigurationSnapshot.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "warehouse_robot_interfaces/msg/detail/configuration_snapshot__rosidl_typesupport_introspection_c.h"
#include "warehouse_robot_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "warehouse_robot_interfaces/msg/detail/configuration_snapshot__functions.h"
#include "warehouse_robot_interfaces/msg/detail/configuration_snapshot__struct.h"


// Include directives for member types
// Member `snapshot_id`
// Member `schema_version`
// Member `software_version`
// Member `git_commit`
// Member `run_mode`
// Member `profile_name`
// Member `map_id`
// Member `map_checksum`
// Member `configuration_checksum`
// Member `snapshot_path`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/time.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__init(message_memory);
}

void warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_fini_function(void * message_memory)
{
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_member_array[11] = {
  {
    "snapshot_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, snapshot_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "schema_version",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, schema_version),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "software_version",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, software_version),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "git_commit",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, git_commit),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "run_mode",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, run_mode),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "profile_name",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, profile_name),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "map_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, map_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "map_checksum",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, map_checksum),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "configuration_checksum",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, configuration_checksum),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "snapshot_path",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, snapshot_path),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "stamp",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__ConfigurationSnapshot, stamp),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_members = {
  "warehouse_robot_interfaces__msg",  // message namespace
  "ConfigurationSnapshot",  // message name
  11,  // number of fields
  sizeof(warehouse_robot_interfaces__msg__ConfigurationSnapshot),
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_member_array,  // message members
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_init_function,  // function to initialize message memory (memory has to be allocated)
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_type_support_handle = {
  0,
  &warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_members,
  get_message_typesupport_handle_function,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_warehouse_robot_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, msg, ConfigurationSnapshot)() {
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_member_array[10].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, builtin_interfaces, msg, Time)();
  if (!warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_type_support_handle.typesupport_identifier) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &warehouse_robot_interfaces__msg__ConfigurationSnapshot__rosidl_typesupport_introspection_c__ConfigurationSnapshot_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
