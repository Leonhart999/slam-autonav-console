// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/MissionStatus.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/mission_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `mission_id`
// Member `state_label`
// Member `stage`
// Member `error_message`
#include "rosidl_runtime_c/string_functions.h"
// Member `current_pose`
#include "geometry_msgs/msg/detail/pose2_d__functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__MissionStatus__init(warehouse_robot_interfaces__msg__MissionStatus * msg)
{
  if (!msg) {
    return false;
  }
  // mission_id
  if (!rosidl_runtime_c__String__init(&msg->mission_id)) {
    warehouse_robot_interfaces__msg__MissionStatus__fini(msg);
    return false;
  }
  // state
  // state_label
  if (!rosidl_runtime_c__String__init(&msg->state_label)) {
    warehouse_robot_interfaces__msg__MissionStatus__fini(msg);
    return false;
  }
  // stage
  if (!rosidl_runtime_c__String__init(&msg->stage)) {
    warehouse_robot_interfaces__msg__MissionStatus__fini(msg);
    return false;
  }
  // progress
  // error_code
  // error_message
  if (!rosidl_runtime_c__String__init(&msg->error_message)) {
    warehouse_robot_interfaces__msg__MissionStatus__fini(msg);
    return false;
  }
  // retry_count
  // current_pose
  if (!geometry_msgs__msg__Pose2D__init(&msg->current_pose)) {
    warehouse_robot_interfaces__msg__MissionStatus__fini(msg);
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__MissionStatus__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__MissionStatus__fini(warehouse_robot_interfaces__msg__MissionStatus * msg)
{
  if (!msg) {
    return;
  }
  // mission_id
  rosidl_runtime_c__String__fini(&msg->mission_id);
  // state
  // state_label
  rosidl_runtime_c__String__fini(&msg->state_label);
  // stage
  rosidl_runtime_c__String__fini(&msg->stage);
  // progress
  // error_code
  // error_message
  rosidl_runtime_c__String__fini(&msg->error_message);
  // retry_count
  // current_pose
  geometry_msgs__msg__Pose2D__fini(&msg->current_pose);
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__MissionStatus__are_equal(const warehouse_robot_interfaces__msg__MissionStatus * lhs, const warehouse_robot_interfaces__msg__MissionStatus * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // mission_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->mission_id), &(rhs->mission_id)))
  {
    return false;
  }
  // state
  if (lhs->state != rhs->state) {
    return false;
  }
  // state_label
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->state_label), &(rhs->state_label)))
  {
    return false;
  }
  // stage
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->stage), &(rhs->stage)))
  {
    return false;
  }
  // progress
  if (lhs->progress != rhs->progress) {
    return false;
  }
  // error_code
  if (lhs->error_code != rhs->error_code) {
    return false;
  }
  // error_message
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->error_message), &(rhs->error_message)))
  {
    return false;
  }
  // retry_count
  if (lhs->retry_count != rhs->retry_count) {
    return false;
  }
  // current_pose
  if (!geometry_msgs__msg__Pose2D__are_equal(
      &(lhs->current_pose), &(rhs->current_pose)))
  {
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__are_equal(
      &(lhs->stamp), &(rhs->stamp)))
  {
    return false;
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__MissionStatus__copy(
  const warehouse_robot_interfaces__msg__MissionStatus * input,
  warehouse_robot_interfaces__msg__MissionStatus * output)
{
  if (!input || !output) {
    return false;
  }
  // mission_id
  if (!rosidl_runtime_c__String__copy(
      &(input->mission_id), &(output->mission_id)))
  {
    return false;
  }
  // state
  output->state = input->state;
  // state_label
  if (!rosidl_runtime_c__String__copy(
      &(input->state_label), &(output->state_label)))
  {
    return false;
  }
  // stage
  if (!rosidl_runtime_c__String__copy(
      &(input->stage), &(output->stage)))
  {
    return false;
  }
  // progress
  output->progress = input->progress;
  // error_code
  output->error_code = input->error_code;
  // error_message
  if (!rosidl_runtime_c__String__copy(
      &(input->error_message), &(output->error_message)))
  {
    return false;
  }
  // retry_count
  output->retry_count = input->retry_count;
  // current_pose
  if (!geometry_msgs__msg__Pose2D__copy(
      &(input->current_pose), &(output->current_pose)))
  {
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__copy(
      &(input->stamp), &(output->stamp)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__msg__MissionStatus *
warehouse_robot_interfaces__msg__MissionStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__MissionStatus * msg = (warehouse_robot_interfaces__msg__MissionStatus *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__MissionStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__MissionStatus));
  bool success = warehouse_robot_interfaces__msg__MissionStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__MissionStatus__destroy(warehouse_robot_interfaces__msg__MissionStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__MissionStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__MissionStatus__Sequence__init(warehouse_robot_interfaces__msg__MissionStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__MissionStatus * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__MissionStatus *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__MissionStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__MissionStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__MissionStatus__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
warehouse_robot_interfaces__msg__MissionStatus__Sequence__fini(warehouse_robot_interfaces__msg__MissionStatus__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      warehouse_robot_interfaces__msg__MissionStatus__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

warehouse_robot_interfaces__msg__MissionStatus__Sequence *
warehouse_robot_interfaces__msg__MissionStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__MissionStatus__Sequence * array = (warehouse_robot_interfaces__msg__MissionStatus__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__MissionStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__MissionStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__MissionStatus__Sequence__destroy(warehouse_robot_interfaces__msg__MissionStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__MissionStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__MissionStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__MissionStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__MissionStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__MissionStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__MissionStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__MissionStatus__Sequence * input,
  warehouse_robot_interfaces__msg__MissionStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__MissionStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__MissionStatus * data =
      (warehouse_robot_interfaces__msg__MissionStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__MissionStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__MissionStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__MissionStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
