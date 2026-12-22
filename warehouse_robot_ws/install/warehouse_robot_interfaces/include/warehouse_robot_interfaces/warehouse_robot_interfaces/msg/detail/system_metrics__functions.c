// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/SystemMetrics.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/system_metrics__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `node_name`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__SystemMetrics__init(warehouse_robot_interfaces__msg__SystemMetrics * msg)
{
  if (!msg) {
    return false;
  }
  // node_name
  if (!rosidl_runtime_c__String__init(&msg->node_name)) {
    warehouse_robot_interfaces__msg__SystemMetrics__fini(msg);
    return false;
  }
  // process_cpu_sec
  // resident_memory_mib
  // publish_frequency_hz
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__SystemMetrics__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__SystemMetrics__fini(warehouse_robot_interfaces__msg__SystemMetrics * msg)
{
  if (!msg) {
    return;
  }
  // node_name
  rosidl_runtime_c__String__fini(&msg->node_name);
  // process_cpu_sec
  // resident_memory_mib
  // publish_frequency_hz
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__SystemMetrics__are_equal(const warehouse_robot_interfaces__msg__SystemMetrics * lhs, const warehouse_robot_interfaces__msg__SystemMetrics * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // node_name
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->node_name), &(rhs->node_name)))
  {
    return false;
  }
  // process_cpu_sec
  if (lhs->process_cpu_sec != rhs->process_cpu_sec) {
    return false;
  }
  // resident_memory_mib
  if (lhs->resident_memory_mib != rhs->resident_memory_mib) {
    return false;
  }
  // publish_frequency_hz
  if (lhs->publish_frequency_hz != rhs->publish_frequency_hz) {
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
warehouse_robot_interfaces__msg__SystemMetrics__copy(
  const warehouse_robot_interfaces__msg__SystemMetrics * input,
  warehouse_robot_interfaces__msg__SystemMetrics * output)
{
  if (!input || !output) {
    return false;
  }
  // node_name
  if (!rosidl_runtime_c__String__copy(
      &(input->node_name), &(output->node_name)))
  {
    return false;
  }
  // process_cpu_sec
  output->process_cpu_sec = input->process_cpu_sec;
  // resident_memory_mib
  output->resident_memory_mib = input->resident_memory_mib;
  // publish_frequency_hz
  output->publish_frequency_hz = input->publish_frequency_hz;
  // stamp
  if (!builtin_interfaces__msg__Time__copy(
      &(input->stamp), &(output->stamp)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__msg__SystemMetrics *
warehouse_robot_interfaces__msg__SystemMetrics__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__SystemMetrics * msg = (warehouse_robot_interfaces__msg__SystemMetrics *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__SystemMetrics), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__SystemMetrics));
  bool success = warehouse_robot_interfaces__msg__SystemMetrics__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__SystemMetrics__destroy(warehouse_robot_interfaces__msg__SystemMetrics * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__SystemMetrics__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__SystemMetrics__Sequence__init(warehouse_robot_interfaces__msg__SystemMetrics__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__SystemMetrics * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__SystemMetrics *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__SystemMetrics), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__SystemMetrics__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__SystemMetrics__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__SystemMetrics__Sequence__fini(warehouse_robot_interfaces__msg__SystemMetrics__Sequence * array)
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
      warehouse_robot_interfaces__msg__SystemMetrics__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__SystemMetrics__Sequence *
warehouse_robot_interfaces__msg__SystemMetrics__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__SystemMetrics__Sequence * array = (warehouse_robot_interfaces__msg__SystemMetrics__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__SystemMetrics__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__SystemMetrics__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__SystemMetrics__Sequence__destroy(warehouse_robot_interfaces__msg__SystemMetrics__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__SystemMetrics__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__SystemMetrics__Sequence__are_equal(const warehouse_robot_interfaces__msg__SystemMetrics__Sequence * lhs, const warehouse_robot_interfaces__msg__SystemMetrics__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__SystemMetrics__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__SystemMetrics__Sequence__copy(
  const warehouse_robot_interfaces__msg__SystemMetrics__Sequence * input,
  warehouse_robot_interfaces__msg__SystemMetrics__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__SystemMetrics);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__SystemMetrics * data =
      (warehouse_robot_interfaces__msg__SystemMetrics *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__SystemMetrics__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__SystemMetrics__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__SystemMetrics__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
