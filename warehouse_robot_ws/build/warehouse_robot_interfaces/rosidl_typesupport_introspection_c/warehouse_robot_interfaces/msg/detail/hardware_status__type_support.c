// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from warehouse_robot_interfaces:msg/HardwareStatus.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "warehouse_robot_interfaces/msg/detail/hardware_status__rosidl_typesupport_introspection_c.h"
#include "warehouse_robot_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "warehouse_robot_interfaces/msg/detail/hardware_status__functions.h"
#include "warehouse_robot_interfaces/msg/detail/hardware_status__struct.h"


// Include directives for member types
// Member `mode_label`
// Member `profile_name`
// Member `capabilities`
// Member `missing_requirements`
// Member `error_code`
// Member `error_message`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/time.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  warehouse_robot_interfaces__msg__HardwareStatus__init(message_memory);
}

void warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_fini_function(void * message_memory)
{
  warehouse_robot_interfaces__msg__HardwareStatus__fini(message_memory);
}

size_t warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__size_function__HardwareStatus__capabilities(
  const void * untyped_member)
{
  const rosidl_runtime_c__String__Sequence * member =
    (const rosidl_runtime_c__String__Sequence *)(untyped_member);
  return member->size;
}

const void * warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_const_function__HardwareStatus__capabilities(
  const void * untyped_member, size_t index)
{
  const rosidl_runtime_c__String__Sequence * member =
    (const rosidl_runtime_c__String__Sequence *)(untyped_member);
  return &member->data[index];
}

void * warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_function__HardwareStatus__capabilities(
  void * untyped_member, size_t index)
{
  rosidl_runtime_c__String__Sequence * member =
    (rosidl_runtime_c__String__Sequence *)(untyped_member);
  return &member->data[index];
}

void warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__fetch_function__HardwareStatus__capabilities(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const rosidl_runtime_c__String * item =
    ((const rosidl_runtime_c__String *)
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_const_function__HardwareStatus__capabilities(untyped_member, index));
  rosidl_runtime_c__String * value =
    (rosidl_runtime_c__String *)(untyped_value);
  *value = *item;
}

void warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__assign_function__HardwareStatus__capabilities(
  void * untyped_member, size_t index, const void * untyped_value)
{
  rosidl_runtime_c__String * item =
    ((rosidl_runtime_c__String *)
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_function__HardwareStatus__capabilities(untyped_member, index));
  const rosidl_runtime_c__String * value =
    (const rosidl_runtime_c__String *)(untyped_value);
  *item = *value;
}

bool warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__resize_function__HardwareStatus__capabilities(
  void * untyped_member, size_t size)
{
  rosidl_runtime_c__String__Sequence * member =
    (rosidl_runtime_c__String__Sequence *)(untyped_member);
  rosidl_runtime_c__String__Sequence__fini(member);
  return rosidl_runtime_c__String__Sequence__init(member, size);
}

size_t warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__size_function__HardwareStatus__missing_requirements(
  const void * untyped_member)
{
  const rosidl_runtime_c__String__Sequence * member =
    (const rosidl_runtime_c__String__Sequence *)(untyped_member);
  return member->size;
}

const void * warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_const_function__HardwareStatus__missing_requirements(
  const void * untyped_member, size_t index)
{
  const rosidl_runtime_c__String__Sequence * member =
    (const rosidl_runtime_c__String__Sequence *)(untyped_member);
  return &member->data[index];
}

void * warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_function__HardwareStatus__missing_requirements(
  void * untyped_member, size_t index)
{
  rosidl_runtime_c__String__Sequence * member =
    (rosidl_runtime_c__String__Sequence *)(untyped_member);
  return &member->data[index];
}

void warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__fetch_function__HardwareStatus__missing_requirements(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const rosidl_runtime_c__String * item =
    ((const rosidl_runtime_c__String *)
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_const_function__HardwareStatus__missing_requirements(untyped_member, index));
  rosidl_runtime_c__String * value =
    (rosidl_runtime_c__String *)(untyped_value);
  *value = *item;
}

void warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__assign_function__HardwareStatus__missing_requirements(
  void * untyped_member, size_t index, const void * untyped_value)
{
  rosidl_runtime_c__String * item =
    ((rosidl_runtime_c__String *)
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_function__HardwareStatus__missing_requirements(untyped_member, index));
  const rosidl_runtime_c__String * value =
    (const rosidl_runtime_c__String *)(untyped_value);
  *item = *value;
}

bool warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__resize_function__HardwareStatus__missing_requirements(
  void * untyped_member, size_t size)
{
  rosidl_runtime_c__String__Sequence * member =
    (rosidl_runtime_c__String__Sequence *)(untyped_member);
  rosidl_runtime_c__String__Sequence__fini(member);
  return rosidl_runtime_c__String__Sequence__init(member, size);
}

static rosidl_typesupport_introspection_c__MessageMember warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_member_array[9] = {
  {
    "mode",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, mode),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "mode_label",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, mode_label),  // bytes offset in struct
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
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, profile_name),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "ready",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, ready),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "capabilities",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, capabilities),  // bytes offset in struct
    NULL,  // default value
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__size_function__HardwareStatus__capabilities,  // size() function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_const_function__HardwareStatus__capabilities,  // get_const(index) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_function__HardwareStatus__capabilities,  // get(index) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__fetch_function__HardwareStatus__capabilities,  // fetch(index, &value) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__assign_function__HardwareStatus__capabilities,  // assign(index, value) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__resize_function__HardwareStatus__capabilities  // resize(index) function pointer
  },
  {
    "missing_requirements",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, missing_requirements),  // bytes offset in struct
    NULL,  // default value
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__size_function__HardwareStatus__missing_requirements,  // size() function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_const_function__HardwareStatus__missing_requirements,  // get_const(index) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__get_function__HardwareStatus__missing_requirements,  // get(index) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__fetch_function__HardwareStatus__missing_requirements,  // fetch(index, &value) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__assign_function__HardwareStatus__missing_requirements,  // assign(index, value) function pointer
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__resize_function__HardwareStatus__missing_requirements  // resize(index) function pointer
  },
  {
    "error_code",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, error_code),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "error_message",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, error_message),  // bytes offset in struct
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
    offsetof(warehouse_robot_interfaces__msg__HardwareStatus, stamp),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_members = {
  "warehouse_robot_interfaces__msg",  // message namespace
  "HardwareStatus",  // message name
  9,  // number of fields
  sizeof(warehouse_robot_interfaces__msg__HardwareStatus),
  warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_member_array,  // message members
  warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_init_function,  // function to initialize message memory (memory has to be allocated)
  warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_type_support_handle = {
  0,
  &warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_members,
  get_message_typesupport_handle_function,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_warehouse_robot_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, msg, HardwareStatus)() {
  warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_member_array[8].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, builtin_interfaces, msg, Time)();
  if (!warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_type_support_handle.typesupport_identifier) {
    warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &warehouse_robot_interfaces__msg__HardwareStatus__rosidl_typesupport_introspection_c__HardwareStatus_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
