// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/FaultState.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/fault_state__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `fault_type`
#include "rosidl_runtime_c/string_functions.h"

bool
warehouse_robot_interfaces__msg__FaultState__init(warehouse_robot_interfaces__msg__FaultState * msg)
{
  if (!msg) {
    return false;
  }
  // fault_type
  if (!rosidl_runtime_c__String__init(&msg->fault_type)) {
    warehouse_robot_interfaces__msg__FaultState__fini(msg);
    return false;
  }
  // value
  // active
  return true;
}

void
warehouse_robot_interfaces__msg__FaultState__fini(warehouse_robot_interfaces__msg__FaultState * msg)
{
  if (!msg) {
    return;
  }
  // fault_type
  rosidl_runtime_c__String__fini(&msg->fault_type);
  // value
  // active
}

bool
warehouse_robot_interfaces__msg__FaultState__are_equal(const warehouse_robot_interfaces__msg__FaultState * lhs, const warehouse_robot_interfaces__msg__FaultState * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // fault_type
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->fault_type), &(rhs->fault_type)))
  {
    return false;
  }
  // value
  if (lhs->value != rhs->value) {
    return false;
  }
  // active
  if (lhs->active != rhs->active) {
    return false;
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__FaultState__copy(
  const warehouse_robot_interfaces__msg__FaultState * input,
  warehouse_robot_interfaces__msg__FaultState * output)
{
  if (!input || !output) {
    return false;
  }
  // fault_type
  if (!rosidl_runtime_c__String__copy(
      &(input->fault_type), &(output->fault_type)))
  {
    return false;
  }
  // value
  output->value = input->value;
  // active
  output->active = input->active;
  return true;
}

warehouse_robot_interfaces__msg__FaultState *
warehouse_robot_interfaces__msg__FaultState__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__FaultState * msg = (warehouse_robot_interfaces__msg__FaultState *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__FaultState), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__FaultState));
  bool success = warehouse_robot_interfaces__msg__FaultState__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__FaultState__destroy(warehouse_robot_interfaces__msg__FaultState * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__FaultState__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__FaultState__Sequence__init(warehouse_robot_interfaces__msg__FaultState__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__FaultState * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__FaultState *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__FaultState), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__FaultState__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__FaultState__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__FaultState__Sequence__fini(warehouse_robot_interfaces__msg__FaultState__Sequence * array)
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
      warehouse_robot_interfaces__msg__FaultState__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__FaultState__Sequence *
warehouse_robot_interfaces__msg__FaultState__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__FaultState__Sequence * array = (warehouse_robot_interfaces__msg__FaultState__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__FaultState__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__FaultState__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__FaultState__Sequence__destroy(warehouse_robot_interfaces__msg__FaultState__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__FaultState__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__FaultState__Sequence__are_equal(const warehouse_robot_interfaces__msg__FaultState__Sequence * lhs, const warehouse_robot_interfaces__msg__FaultState__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__FaultState__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__FaultState__Sequence__copy(
  const warehouse_robot_interfaces__msg__FaultState__Sequence * input,
  warehouse_robot_interfaces__msg__FaultState__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__FaultState);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__FaultState * data =
      (warehouse_robot_interfaces__msg__FaultState *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__FaultState__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__FaultState__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__FaultState__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
