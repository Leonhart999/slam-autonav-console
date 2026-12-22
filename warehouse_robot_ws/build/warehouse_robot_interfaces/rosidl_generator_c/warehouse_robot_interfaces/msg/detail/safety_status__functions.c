// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/SafetyStatus.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/safety_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `reason`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__SafetyStatus__init(warehouse_robot_interfaces__msg__SafetyStatus * msg)
{
  if (!msg) {
    return false;
  }
  // command_allowed
  // latched
  // reason
  if (!rosidl_runtime_c__String__init(&msg->reason)) {
    warehouse_robot_interfaces__msg__SafetyStatus__fini(msg);
    return false;
  }
  // emergency_stop
  // bumper_pressed
  // localization_required
  // scan_age_sec
  // odom_age_sec
  // battery_age_sec
  // localization_age_sec
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__SafetyStatus__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__SafetyStatus__fini(warehouse_robot_interfaces__msg__SafetyStatus * msg)
{
  if (!msg) {
    return;
  }
  // command_allowed
  // latched
  // reason
  rosidl_runtime_c__String__fini(&msg->reason);
  // emergency_stop
  // bumper_pressed
  // localization_required
  // scan_age_sec
  // odom_age_sec
  // battery_age_sec
  // localization_age_sec
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__SafetyStatus__are_equal(const warehouse_robot_interfaces__msg__SafetyStatus * lhs, const warehouse_robot_interfaces__msg__SafetyStatus * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // command_allowed
  if (lhs->command_allowed != rhs->command_allowed) {
    return false;
  }
  // latched
  if (lhs->latched != rhs->latched) {
    return false;
  }
  // reason
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->reason), &(rhs->reason)))
  {
    return false;
  }
  // emergency_stop
  if (lhs->emergency_stop != rhs->emergency_stop) {
    return false;
  }
  // bumper_pressed
  if (lhs->bumper_pressed != rhs->bumper_pressed) {
    return false;
  }
  // localization_required
  if (lhs->localization_required != rhs->localization_required) {
    return false;
  }
  // scan_age_sec
  if (lhs->scan_age_sec != rhs->scan_age_sec) {
    return false;
  }
  // odom_age_sec
  if (lhs->odom_age_sec != rhs->odom_age_sec) {
    return false;
  }
  // battery_age_sec
  if (lhs->battery_age_sec != rhs->battery_age_sec) {
    return false;
  }
  // localization_age_sec
  if (lhs->localization_age_sec != rhs->localization_age_sec) {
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
warehouse_robot_interfaces__msg__SafetyStatus__copy(
  const warehouse_robot_interfaces__msg__SafetyStatus * input,
  warehouse_robot_interfaces__msg__SafetyStatus * output)
{
  if (!input || !output) {
    return false;
  }
  // command_allowed
  output->command_allowed = input->command_allowed;
  // latched
  output->latched = input->latched;
  // reason
  if (!rosidl_runtime_c__String__copy(
      &(input->reason), &(output->reason)))
  {
    return false;
  }
  // emergency_stop
  output->emergency_stop = input->emergency_stop;
  // bumper_pressed
  output->bumper_pressed = input->bumper_pressed;
  // localization_required
  output->localization_required = input->localization_required;
  // scan_age_sec
  output->scan_age_sec = input->scan_age_sec;
  // odom_age_sec
  output->odom_age_sec = input->odom_age_sec;
  // battery_age_sec
  output->battery_age_sec = input->battery_age_sec;
  // localization_age_sec
  output->localization_age_sec = input->localization_age_sec;
  // stamp
  if (!builtin_interfaces__msg__Time__copy(
      &(input->stamp), &(output->stamp)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__msg__SafetyStatus *
warehouse_robot_interfaces__msg__SafetyStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__SafetyStatus * msg = (warehouse_robot_interfaces__msg__SafetyStatus *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__SafetyStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__SafetyStatus));
  bool success = warehouse_robot_interfaces__msg__SafetyStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__SafetyStatus__destroy(warehouse_robot_interfaces__msg__SafetyStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__SafetyStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__SafetyStatus__Sequence__init(warehouse_robot_interfaces__msg__SafetyStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__SafetyStatus * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__SafetyStatus *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__SafetyStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__SafetyStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__SafetyStatus__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__SafetyStatus__Sequence__fini(warehouse_robot_interfaces__msg__SafetyStatus__Sequence * array)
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
      warehouse_robot_interfaces__msg__SafetyStatus__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__SafetyStatus__Sequence *
warehouse_robot_interfaces__msg__SafetyStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__SafetyStatus__Sequence * array = (warehouse_robot_interfaces__msg__SafetyStatus__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__SafetyStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__SafetyStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__SafetyStatus__Sequence__destroy(warehouse_robot_interfaces__msg__SafetyStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__SafetyStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__SafetyStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__SafetyStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__SafetyStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__SafetyStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__SafetyStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__SafetyStatus__Sequence * input,
  warehouse_robot_interfaces__msg__SafetyStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__SafetyStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__SafetyStatus * data =
      (warehouse_robot_interfaces__msg__SafetyStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__SafetyStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__SafetyStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__SafetyStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
