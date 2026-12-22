// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/TransportFaultStatus.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/transport_fault_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `target`
// Member `fault_type`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__TransportFaultStatus__init(warehouse_robot_interfaces__msg__TransportFaultStatus * msg)
{
  if (!msg) {
    return false;
  }
  // target
  if (!rosidl_runtime_c__String__init(&msg->target)) {
    warehouse_robot_interfaces__msg__TransportFaultStatus__fini(msg);
    return false;
  }
  // fault_type
  if (!rosidl_runtime_c__String__init(&msg->fault_type)) {
    warehouse_robot_interfaces__msg__TransportFaultStatus__fini(msg);
    return false;
  }
  // active
  // value
  // duration_sec
  // remaining_sec
  // seed
  // received_count
  // forwarded_count
  // dropped_count
  // duplicated_count
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__TransportFaultStatus__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__TransportFaultStatus__fini(warehouse_robot_interfaces__msg__TransportFaultStatus * msg)
{
  if (!msg) {
    return;
  }
  // target
  rosidl_runtime_c__String__fini(&msg->target);
  // fault_type
  rosidl_runtime_c__String__fini(&msg->fault_type);
  // active
  // value
  // duration_sec
  // remaining_sec
  // seed
  // received_count
  // forwarded_count
  // dropped_count
  // duplicated_count
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__TransportFaultStatus__are_equal(const warehouse_robot_interfaces__msg__TransportFaultStatus * lhs, const warehouse_robot_interfaces__msg__TransportFaultStatus * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // target
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->target), &(rhs->target)))
  {
    return false;
  }
  // fault_type
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->fault_type), &(rhs->fault_type)))
  {
    return false;
  }
  // active
  if (lhs->active != rhs->active) {
    return false;
  }
  // value
  if (lhs->value != rhs->value) {
    return false;
  }
  // duration_sec
  if (lhs->duration_sec != rhs->duration_sec) {
    return false;
  }
  // remaining_sec
  if (lhs->remaining_sec != rhs->remaining_sec) {
    return false;
  }
  // seed
  if (lhs->seed != rhs->seed) {
    return false;
  }
  // received_count
  if (lhs->received_count != rhs->received_count) {
    return false;
  }
  // forwarded_count
  if (lhs->forwarded_count != rhs->forwarded_count) {
    return false;
  }
  // dropped_count
  if (lhs->dropped_count != rhs->dropped_count) {
    return false;
  }
  // duplicated_count
  if (lhs->duplicated_count != rhs->duplicated_count) {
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
warehouse_robot_interfaces__msg__TransportFaultStatus__copy(
  const warehouse_robot_interfaces__msg__TransportFaultStatus * input,
  warehouse_robot_interfaces__msg__TransportFaultStatus * output)
{
  if (!input || !output) {
    return false;
  }
  // target
  if (!rosidl_runtime_c__String__copy(
      &(input->target), &(output->target)))
  {
    return false;
  }
  // fault_type
  if (!rosidl_runtime_c__String__copy(
      &(input->fault_type), &(output->fault_type)))
  {
    return false;
  }
  // active
  output->active = input->active;
  // value
  output->value = input->value;
  // duration_sec
  output->duration_sec = input->duration_sec;
  // remaining_sec
  output->remaining_sec = input->remaining_sec;
  // seed
  output->seed = input->seed;
  // received_count
  output->received_count = input->received_count;
  // forwarded_count
  output->forwarded_count = input->forwarded_count;
  // dropped_count
  output->dropped_count = input->dropped_count;
  // duplicated_count
  output->duplicated_count = input->duplicated_count;
  // stamp
  if (!builtin_interfaces__msg__Time__copy(
      &(input->stamp), &(output->stamp)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__msg__TransportFaultStatus *
warehouse_robot_interfaces__msg__TransportFaultStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__TransportFaultStatus * msg = (warehouse_robot_interfaces__msg__TransportFaultStatus *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__TransportFaultStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__TransportFaultStatus));
  bool success = warehouse_robot_interfaces__msg__TransportFaultStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__TransportFaultStatus__destroy(warehouse_robot_interfaces__msg__TransportFaultStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__TransportFaultStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__init(warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__TransportFaultStatus * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__TransportFaultStatus *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__TransportFaultStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__TransportFaultStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__TransportFaultStatus__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__fini(warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * array)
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
      warehouse_robot_interfaces__msg__TransportFaultStatus__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence *
warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * array = (warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__destroy(warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__TransportFaultStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * input,
  warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__TransportFaultStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__TransportFaultStatus * data =
      (warehouse_robot_interfaces__msg__TransportFaultStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__TransportFaultStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__TransportFaultStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__TransportFaultStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
