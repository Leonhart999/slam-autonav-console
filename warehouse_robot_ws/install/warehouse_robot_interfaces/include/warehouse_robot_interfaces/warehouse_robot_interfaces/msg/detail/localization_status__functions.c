// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/LocalizationStatus.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/localization_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `state_label`
// Member `map_id`
// Member `map_checksum`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__LocalizationStatus__init(warehouse_robot_interfaces__msg__LocalizationStatus * msg)
{
  if (!msg) {
    return false;
  }
  // localized
  // state
  // state_label
  if (!rosidl_runtime_c__String__init(&msg->state_label)) {
    warehouse_robot_interfaces__msg__LocalizationStatus__fini(msg);
    return false;
  }
  // position_variance
  // yaw_variance
  // data_age_sec
  // map_id
  if (!rosidl_runtime_c__String__init(&msg->map_id)) {
    warehouse_robot_interfaces__msg__LocalizationStatus__fini(msg);
    return false;
  }
  // map_checksum
  if (!rosidl_runtime_c__String__init(&msg->map_checksum)) {
    warehouse_robot_interfaces__msg__LocalizationStatus__fini(msg);
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__LocalizationStatus__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__LocalizationStatus__fini(warehouse_robot_interfaces__msg__LocalizationStatus * msg)
{
  if (!msg) {
    return;
  }
  // localized
  // state
  // state_label
  rosidl_runtime_c__String__fini(&msg->state_label);
  // position_variance
  // yaw_variance
  // data_age_sec
  // map_id
  rosidl_runtime_c__String__fini(&msg->map_id);
  // map_checksum
  rosidl_runtime_c__String__fini(&msg->map_checksum);
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__LocalizationStatus__are_equal(const warehouse_robot_interfaces__msg__LocalizationStatus * lhs, const warehouse_robot_interfaces__msg__LocalizationStatus * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // localized
  if (lhs->localized != rhs->localized) {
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
  // position_variance
  if (lhs->position_variance != rhs->position_variance) {
    return false;
  }
  // yaw_variance
  if (lhs->yaw_variance != rhs->yaw_variance) {
    return false;
  }
  // data_age_sec
  if (lhs->data_age_sec != rhs->data_age_sec) {
    return false;
  }
  // map_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->map_id), &(rhs->map_id)))
  {
    return false;
  }
  // map_checksum
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->map_checksum), &(rhs->map_checksum)))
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
warehouse_robot_interfaces__msg__LocalizationStatus__copy(
  const warehouse_robot_interfaces__msg__LocalizationStatus * input,
  warehouse_robot_interfaces__msg__LocalizationStatus * output)
{
  if (!input || !output) {
    return false;
  }
  // localized
  output->localized = input->localized;
  // state
  output->state = input->state;
  // state_label
  if (!rosidl_runtime_c__String__copy(
      &(input->state_label), &(output->state_label)))
  {
    return false;
  }
  // position_variance
  output->position_variance = input->position_variance;
  // yaw_variance
  output->yaw_variance = input->yaw_variance;
  // data_age_sec
  output->data_age_sec = input->data_age_sec;
  // map_id
  if (!rosidl_runtime_c__String__copy(
      &(input->map_id), &(output->map_id)))
  {
    return false;
  }
  // map_checksum
  if (!rosidl_runtime_c__String__copy(
      &(input->map_checksum), &(output->map_checksum)))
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

warehouse_robot_interfaces__msg__LocalizationStatus *
warehouse_robot_interfaces__msg__LocalizationStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__LocalizationStatus * msg = (warehouse_robot_interfaces__msg__LocalizationStatus *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__LocalizationStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__LocalizationStatus));
  bool success = warehouse_robot_interfaces__msg__LocalizationStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__LocalizationStatus__destroy(warehouse_robot_interfaces__msg__LocalizationStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__LocalizationStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__init(warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__LocalizationStatus * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__LocalizationStatus *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__LocalizationStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__LocalizationStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__LocalizationStatus__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__fini(warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * array)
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
      warehouse_robot_interfaces__msg__LocalizationStatus__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__LocalizationStatus__Sequence *
warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * array = (warehouse_robot_interfaces__msg__LocalizationStatus__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__LocalizationStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__destroy(warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__LocalizationStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * input,
  warehouse_robot_interfaces__msg__LocalizationStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__LocalizationStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__LocalizationStatus * data =
      (warehouse_robot_interfaces__msg__LocalizationStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__LocalizationStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__LocalizationStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__LocalizationStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
