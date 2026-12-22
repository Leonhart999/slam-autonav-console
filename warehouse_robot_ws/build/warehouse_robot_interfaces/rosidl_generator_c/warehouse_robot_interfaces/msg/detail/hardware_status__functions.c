// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/HardwareStatus.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/hardware_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `mode_label`
// Member `profile_name`
// Member `capabilities`
// Member `missing_requirements`
// Member `error_code`
// Member `error_message`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__HardwareStatus__init(warehouse_robot_interfaces__msg__HardwareStatus * msg)
{
  if (!msg) {
    return false;
  }
  // mode
  // mode_label
  if (!rosidl_runtime_c__String__init(&msg->mode_label)) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
    return false;
  }
  // profile_name
  if (!rosidl_runtime_c__String__init(&msg->profile_name)) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
    return false;
  }
  // ready
  // capabilities
  if (!rosidl_runtime_c__String__Sequence__init(&msg->capabilities, 0)) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
    return false;
  }
  // missing_requirements
  if (!rosidl_runtime_c__String__Sequence__init(&msg->missing_requirements, 0)) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
    return false;
  }
  // error_code
  if (!rosidl_runtime_c__String__init(&msg->error_code)) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
    return false;
  }
  // error_message
  if (!rosidl_runtime_c__String__init(&msg->error_message)) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__HardwareStatus__fini(warehouse_robot_interfaces__msg__HardwareStatus * msg)
{
  if (!msg) {
    return;
  }
  // mode
  // mode_label
  rosidl_runtime_c__String__fini(&msg->mode_label);
  // profile_name
  rosidl_runtime_c__String__fini(&msg->profile_name);
  // ready
  // capabilities
  rosidl_runtime_c__String__Sequence__fini(&msg->capabilities);
  // missing_requirements
  rosidl_runtime_c__String__Sequence__fini(&msg->missing_requirements);
  // error_code
  rosidl_runtime_c__String__fini(&msg->error_code);
  // error_message
  rosidl_runtime_c__String__fini(&msg->error_message);
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__HardwareStatus__are_equal(const warehouse_robot_interfaces__msg__HardwareStatus * lhs, const warehouse_robot_interfaces__msg__HardwareStatus * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // mode
  if (lhs->mode != rhs->mode) {
    return false;
  }
  // mode_label
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->mode_label), &(rhs->mode_label)))
  {
    return false;
  }
  // profile_name
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->profile_name), &(rhs->profile_name)))
  {
    return false;
  }
  // ready
  if (lhs->ready != rhs->ready) {
    return false;
  }
  // capabilities
  if (!rosidl_runtime_c__String__Sequence__are_equal(
      &(lhs->capabilities), &(rhs->capabilities)))
  {
    return false;
  }
  // missing_requirements
  if (!rosidl_runtime_c__String__Sequence__are_equal(
      &(lhs->missing_requirements), &(rhs->missing_requirements)))
  {
    return false;
  }
  // error_code
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->error_code), &(rhs->error_code)))
  {
    return false;
  }
  // error_message
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->error_message), &(rhs->error_message)))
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
warehouse_robot_interfaces__msg__HardwareStatus__copy(
  const warehouse_robot_interfaces__msg__HardwareStatus * input,
  warehouse_robot_interfaces__msg__HardwareStatus * output)
{
  if (!input || !output) {
    return false;
  }
  // mode
  output->mode = input->mode;
  // mode_label
  if (!rosidl_runtime_c__String__copy(
      &(input->mode_label), &(output->mode_label)))
  {
    return false;
  }
  // profile_name
  if (!rosidl_runtime_c__String__copy(
      &(input->profile_name), &(output->profile_name)))
  {
    return false;
  }
  // ready
  output->ready = input->ready;
  // capabilities
  if (!rosidl_runtime_c__String__Sequence__copy(
      &(input->capabilities), &(output->capabilities)))
  {
    return false;
  }
  // missing_requirements
  if (!rosidl_runtime_c__String__Sequence__copy(
      &(input->missing_requirements), &(output->missing_requirements)))
  {
    return false;
  }
  // error_code
  if (!rosidl_runtime_c__String__copy(
      &(input->error_code), &(output->error_code)))
  {
    return false;
  }
  // error_message
  if (!rosidl_runtime_c__String__copy(
      &(input->error_message), &(output->error_message)))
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

warehouse_robot_interfaces__msg__HardwareStatus *
warehouse_robot_interfaces__msg__HardwareStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__HardwareStatus * msg = (warehouse_robot_interfaces__msg__HardwareStatus *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__HardwareStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__HardwareStatus));
  bool success = warehouse_robot_interfaces__msg__HardwareStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__HardwareStatus__destroy(warehouse_robot_interfaces__msg__HardwareStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__HardwareStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__HardwareStatus__Sequence__init(warehouse_robot_interfaces__msg__HardwareStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__HardwareStatus * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__HardwareStatus *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__HardwareStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__HardwareStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__HardwareStatus__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__HardwareStatus__Sequence__fini(warehouse_robot_interfaces__msg__HardwareStatus__Sequence * array)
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
      warehouse_robot_interfaces__msg__HardwareStatus__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__HardwareStatus__Sequence *
warehouse_robot_interfaces__msg__HardwareStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__HardwareStatus__Sequence * array = (warehouse_robot_interfaces__msg__HardwareStatus__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__HardwareStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__HardwareStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__HardwareStatus__Sequence__destroy(warehouse_robot_interfaces__msg__HardwareStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__HardwareStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__HardwareStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__HardwareStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__HardwareStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__HardwareStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__HardwareStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__HardwareStatus__Sequence * input,
  warehouse_robot_interfaces__msg__HardwareStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__HardwareStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__HardwareStatus * data =
      (warehouse_robot_interfaces__msg__HardwareStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__HardwareStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__HardwareStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__HardwareStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
