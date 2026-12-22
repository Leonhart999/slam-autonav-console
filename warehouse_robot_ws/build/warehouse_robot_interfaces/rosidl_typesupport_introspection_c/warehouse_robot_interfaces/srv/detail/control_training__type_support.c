// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from warehouse_robot_interfaces:srv/ControlTraining.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "warehouse_robot_interfaces/srv/detail/control_training__rosidl_typesupport_introspection_c.h"
#include "warehouse_robot_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "warehouse_robot_interfaces/srv/detail/control_training__functions.h"
#include "warehouse_robot_interfaces/srv/detail/control_training__struct.h"


// Include directives for member types
// Member `experiment_id`
// Member `student_id`
// Member `class_batch`
// Member `evidence_json`
// Member `output_dir`
#include "rosidl_runtime_c/string_functions.h"

#ifdef __cplusplus
extern "C"
{
#endif

void warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  warehouse_robot_interfaces__srv__ControlTraining_Request__init(message_memory);
}

void warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_fini_function(void * message_memory)
{
  warehouse_robot_interfaces__srv__ControlTraining_Request__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_member_array[6] = {
  {
    "experiment_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Request, experiment_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "command",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Request, command),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "student_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Request, student_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "class_batch",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Request, class_batch),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "evidence_json",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Request, evidence_json),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "output_dir",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Request, output_dir),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_members = {
  "warehouse_robot_interfaces__srv",  // message namespace
  "ControlTraining_Request",  // message name
  6,  // number of fields
  sizeof(warehouse_robot_interfaces__srv__ControlTraining_Request),
  warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_member_array,  // message members
  warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_init_function,  // function to initialize message memory (memory has to be allocated)
  warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_type_support_handle = {
  0,
  &warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_members,
  get_message_typesupport_handle_function,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_warehouse_robot_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, srv, ControlTraining_Request)() {
  if (!warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_type_support_handle.typesupport_identifier) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &warehouse_robot_interfaces__srv__ControlTraining_Request__rosidl_typesupport_introspection_c__ControlTraining_Request_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

// already included above
// #include <stddef.h>
// already included above
// #include "warehouse_robot_interfaces/srv/detail/control_training__rosidl_typesupport_introspection_c.h"
// already included above
// #include "warehouse_robot_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
// already included above
// #include "rosidl_typesupport_introspection_c/field_types.h"
// already included above
// #include "rosidl_typesupport_introspection_c/identifier.h"
// already included above
// #include "rosidl_typesupport_introspection_c/message_introspection.h"
// already included above
// #include "warehouse_robot_interfaces/srv/detail/control_training__functions.h"
// already included above
// #include "warehouse_robot_interfaces/srv/detail/control_training__struct.h"


// Include directives for member types
// Member `result_path`
// Member `message`
// already included above
// #include "rosidl_runtime_c/string_functions.h"

#ifdef __cplusplus
extern "C"
{
#endif

void warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  warehouse_robot_interfaces__srv__ControlTraining_Response__init(message_memory);
}

void warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_fini_function(void * message_memory)
{
  warehouse_robot_interfaces__srv__ControlTraining_Response__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_member_array[5] = {
  {
    "accepted",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Response, accepted),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "state",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Response, state),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "score",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Response, score),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "result_path",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Response, result_path),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "message",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(warehouse_robot_interfaces__srv__ControlTraining_Response, message),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_members = {
  "warehouse_robot_interfaces__srv",  // message namespace
  "ControlTraining_Response",  // message name
  5,  // number of fields
  sizeof(warehouse_robot_interfaces__srv__ControlTraining_Response),
  warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_member_array,  // message members
  warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_init_function,  // function to initialize message memory (memory has to be allocated)
  warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_type_support_handle = {
  0,
  &warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_members,
  get_message_typesupport_handle_function,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_warehouse_robot_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, srv, ControlTraining_Response)() {
  if (!warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_type_support_handle.typesupport_identifier) {
    warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &warehouse_robot_interfaces__srv__ControlTraining_Response__rosidl_typesupport_introspection_c__ControlTraining_Response_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

#include "rosidl_runtime_c/service_type_support_struct.h"
// already included above
// #include "warehouse_robot_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
// already included above
// #include "warehouse_robot_interfaces/srv/detail/control_training__rosidl_typesupport_introspection_c.h"
// already included above
// #include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/service_introspection.h"

// this is intentionally not const to allow initialization later to prevent an initialization race
static rosidl_typesupport_introspection_c__ServiceMembers warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_service_members = {
  "warehouse_robot_interfaces__srv",  // service namespace
  "ControlTraining",  // service name
  // these two fields are initialized below on the first access
  NULL,  // request message
  // warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_Request_message_type_support_handle,
  NULL  // response message
  // warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_Response_message_type_support_handle
};

static rosidl_service_type_support_t warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_service_type_support_handle = {
  0,
  &warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_service_members,
  get_service_typesupport_handle_function,
};

// Forward declaration of request/response type support functions
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, srv, ControlTraining_Request)();

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, srv, ControlTraining_Response)();

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_warehouse_robot_interfaces
const rosidl_service_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, srv, ControlTraining)() {
  if (!warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_service_type_support_handle.typesupport_identifier) {
    warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_service_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  rosidl_typesupport_introspection_c__ServiceMembers * service_members =
    (rosidl_typesupport_introspection_c__ServiceMembers *)warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_service_type_support_handle.data;

  if (!service_members->request_members_) {
    service_members->request_members_ =
      (const rosidl_typesupport_introspection_c__MessageMembers *)
      ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, srv, ControlTraining_Request)()->data;
  }
  if (!service_members->response_members_) {
    service_members->response_members_ =
      (const rosidl_typesupport_introspection_c__MessageMembers *)
      ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, warehouse_robot_interfaces, srv, ControlTraining_Response)()->data;
  }

  return &warehouse_robot_interfaces__srv__detail__control_training__rosidl_typesupport_introspection_c__ControlTraining_service_type_support_handle;
}
