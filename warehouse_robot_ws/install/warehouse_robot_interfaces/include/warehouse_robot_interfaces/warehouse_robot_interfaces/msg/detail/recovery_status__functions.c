// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/RecoveryStatus.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/recovery_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `state_label`
// Member `mission_id`
// Member `stage`
// Member `strategy`
// Member `reason`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__RecoveryStatus__init(warehouse_robot_interfaces__msg__RecoveryStatus * msg)
{
  if (!msg) {
    return false;
  }
  // state
  // state_label
  if (!rosidl_runtime_c__String__init(&msg->state_label)) {
    warehouse_robot_interfaces__msg__RecoveryStatus__fini(msg);
    return false;
  }
  // mission_id
  if (!rosidl_runtime_c__String__init(&msg->mission_id)) {
    warehouse_robot_interfaces__msg__RecoveryStatus__fini(msg);
    return false;
  }
  // stage
  if (!rosidl_runtime_c__String__init(&msg->stage)) {
    warehouse_robot_interfaces__msg__RecoveryStatus__fini(msg);
    return false;
  }
  // strategy
  if (!rosidl_runtime_c__String__init(&msg->strategy)) {
    warehouse_robot_interfaces__msg__RecoveryStatus__fini(msg);
    return false;
  }
  // attempt
  // maximum_attempts
  // trigger_error_code
  // reason
  if (!rosidl_runtime_c__String__init(&msg->reason)) {
    warehouse_robot_interfaces__msg__RecoveryStatus__fini(msg);
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__RecoveryStatus__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__RecoveryStatus__fini(warehouse_robot_interfaces__msg__RecoveryStatus * msg)
{
  if (!msg) {
    return;
  }
  // state
  // state_label
  rosidl_runtime_c__String__fini(&msg->state_label);
  // mission_id
  rosidl_runtime_c__String__fini(&msg->mission_id);
  // stage
  rosidl_runtime_c__String__fini(&msg->stage);
  // strategy
  rosidl_runtime_c__String__fini(&msg->strategy);
  // attempt
  // maximum_attempts
  // trigger_error_code
  // reason
  rosidl_runtime_c__String__fini(&msg->reason);
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__RecoveryStatus__are_equal(const warehouse_robot_interfaces__msg__RecoveryStatus * lhs, const warehouse_robot_interfaces__msg__RecoveryStatus * rhs)
{
  if (!lhs || !rhs) {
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
  // mission_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->mission_id), &(rhs->mission_id)))
  {
    return false;
  }
  // stage
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->stage), &(rhs->stage)))
  {
    return false;
  }
  // strategy
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->strategy), &(rhs->strategy)))
  {
    return false;
  }
  // attempt
  if (lhs->attempt != rhs->attempt) {
    return false;
  }
  // maximum_attempts
  if (lhs->maximum_attempts != rhs->maximum_attempts) {
    return false;
  }
  // trigger_error_code
  if (lhs->trigger_error_code != rhs->trigger_error_code) {
    return false;
  }
  // reason
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->reason), &(rhs->reason)))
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
warehouse_robot_interfaces__msg__RecoveryStatus__copy(
  const warehouse_robot_interfaces__msg__RecoveryStatus * input,
  warehouse_robot_interfaces__msg__RecoveryStatus * output)
{
  if (!input || !output) {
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
  // mission_id
  if (!rosidl_runtime_c__String__copy(
      &(input->mission_id), &(output->mission_id)))
  {
    return false;
  }
  // stage
  if (!rosidl_runtime_c__String__copy(
      &(input->stage), &(output->stage)))
  {
    return false;
  }
  // strategy
  if (!rosidl_runtime_c__String__copy(
      &(input->strategy), &(output->strategy)))
  {
    return false;
  }
  // attempt
  output->attempt = input->attempt;
  // maximum_attempts
  output->maximum_attempts = input->maximum_attempts;
  // trigger_error_code
  output->trigger_error_code = input->trigger_error_code;
  // reason
  if (!rosidl_runtime_c__String__copy(
      &(input->reason), &(output->reason)))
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

warehouse_robot_interfaces__msg__RecoveryStatus *
warehouse_robot_interfaces__msg__RecoveryStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__RecoveryStatus * msg = (warehouse_robot_interfaces__msg__RecoveryStatus *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__RecoveryStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__RecoveryStatus));
  bool success = warehouse_robot_interfaces__msg__RecoveryStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__RecoveryStatus__destroy(warehouse_robot_interfaces__msg__RecoveryStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__RecoveryStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__init(warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__RecoveryStatus * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__RecoveryStatus *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__RecoveryStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__RecoveryStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__RecoveryStatus__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__fini(warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * array)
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
      warehouse_robot_interfaces__msg__RecoveryStatus__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__RecoveryStatus__Sequence *
warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * array = (warehouse_robot_interfaces__msg__RecoveryStatus__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__RecoveryStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__destroy(warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__RecoveryStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * input,
  warehouse_robot_interfaces__msg__RecoveryStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__RecoveryStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__RecoveryStatus * data =
      (warehouse_robot_interfaces__msg__RecoveryStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__RecoveryStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__RecoveryStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__RecoveryStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
