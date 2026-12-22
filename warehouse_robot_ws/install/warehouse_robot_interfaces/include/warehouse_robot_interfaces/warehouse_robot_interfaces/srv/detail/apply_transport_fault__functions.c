// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:srv/ApplyTransportFault.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/srv/detail/apply_transport_fault__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

// Include directives for member types
// Member `target`
// Member `fault_type`
#include "rosidl_runtime_c/string_functions.h"

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__init(warehouse_robot_interfaces__srv__ApplyTransportFault_Request * msg)
{
  if (!msg) {
    return false;
  }
  // target
  if (!rosidl_runtime_c__String__init(&msg->target)) {
    warehouse_robot_interfaces__srv__ApplyTransportFault_Request__fini(msg);
    return false;
  }
  // fault_type
  if (!rosidl_runtime_c__String__init(&msg->fault_type)) {
    warehouse_robot_interfaces__srv__ApplyTransportFault_Request__fini(msg);
    return false;
  }
  // value
  // duration_sec
  // seed
  return true;
}

void
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__fini(warehouse_robot_interfaces__srv__ApplyTransportFault_Request * msg)
{
  if (!msg) {
    return;
  }
  // target
  rosidl_runtime_c__String__fini(&msg->target);
  // fault_type
  rosidl_runtime_c__String__fini(&msg->fault_type);
  // value
  // duration_sec
  // seed
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__are_equal(const warehouse_robot_interfaces__srv__ApplyTransportFault_Request * lhs, const warehouse_robot_interfaces__srv__ApplyTransportFault_Request * rhs)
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
  // value
  if (lhs->value != rhs->value) {
    return false;
  }
  // duration_sec
  if (lhs->duration_sec != rhs->duration_sec) {
    return false;
  }
  // seed
  if (lhs->seed != rhs->seed) {
    return false;
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__copy(
  const warehouse_robot_interfaces__srv__ApplyTransportFault_Request * input,
  warehouse_robot_interfaces__srv__ApplyTransportFault_Request * output)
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
  // value
  output->value = input->value;
  // duration_sec
  output->duration_sec = input->duration_sec;
  // seed
  output->seed = input->seed;
  return true;
}

warehouse_robot_interfaces__srv__ApplyTransportFault_Request *
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ApplyTransportFault_Request * msg = (warehouse_robot_interfaces__srv__ApplyTransportFault_Request *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Request));
  bool success = warehouse_robot_interfaces__srv__ApplyTransportFault_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__destroy(warehouse_robot_interfaces__srv__ApplyTransportFault_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__srv__ApplyTransportFault_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__init(warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ApplyTransportFault_Request * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__srv__ApplyTransportFault_Request *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__srv__ApplyTransportFault_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__srv__ApplyTransportFault_Request__fini(&data[i - 1]);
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
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__fini(warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * array)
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
      warehouse_robot_interfaces__srv__ApplyTransportFault_Request__fini(&array->data[i]);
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

warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence *
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * array = (warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__destroy(warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__are_equal(const warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * lhs, const warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ApplyTransportFault_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__copy(
  const warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * input,
  warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__srv__ApplyTransportFault_Request * data =
      (warehouse_robot_interfaces__srv__ApplyTransportFault_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__srv__ApplyTransportFault_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__srv__ApplyTransportFault_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ApplyTransportFault_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


// Include directives for member types
// Member `message`
// already included above
// #include "rosidl_runtime_c/string_functions.h"

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__init(warehouse_robot_interfaces__srv__ApplyTransportFault_Response * msg)
{
  if (!msg) {
    return false;
  }
  // accepted
  // message
  if (!rosidl_runtime_c__String__init(&msg->message)) {
    warehouse_robot_interfaces__srv__ApplyTransportFault_Response__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__fini(warehouse_robot_interfaces__srv__ApplyTransportFault_Response * msg)
{
  if (!msg) {
    return;
  }
  // accepted
  // message
  rosidl_runtime_c__String__fini(&msg->message);
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__are_equal(const warehouse_robot_interfaces__srv__ApplyTransportFault_Response * lhs, const warehouse_robot_interfaces__srv__ApplyTransportFault_Response * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // accepted
  if (lhs->accepted != rhs->accepted) {
    return false;
  }
  // message
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->message), &(rhs->message)))
  {
    return false;
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__copy(
  const warehouse_robot_interfaces__srv__ApplyTransportFault_Response * input,
  warehouse_robot_interfaces__srv__ApplyTransportFault_Response * output)
{
  if (!input || !output) {
    return false;
  }
  // accepted
  output->accepted = input->accepted;
  // message
  if (!rosidl_runtime_c__String__copy(
      &(input->message), &(output->message)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__srv__ApplyTransportFault_Response *
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ApplyTransportFault_Response * msg = (warehouse_robot_interfaces__srv__ApplyTransportFault_Response *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Response));
  bool success = warehouse_robot_interfaces__srv__ApplyTransportFault_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__destroy(warehouse_robot_interfaces__srv__ApplyTransportFault_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__srv__ApplyTransportFault_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__init(warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ApplyTransportFault_Response * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__srv__ApplyTransportFault_Response *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__srv__ApplyTransportFault_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__srv__ApplyTransportFault_Response__fini(&data[i - 1]);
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
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__fini(warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * array)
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
      warehouse_robot_interfaces__srv__ApplyTransportFault_Response__fini(&array->data[i]);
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

warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence *
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * array = (warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__destroy(warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__are_equal(const warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * lhs, const warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ApplyTransportFault_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__copy(
  const warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * input,
  warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__srv__ApplyTransportFault_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__srv__ApplyTransportFault_Response * data =
      (warehouse_robot_interfaces__srv__ApplyTransportFault_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__srv__ApplyTransportFault_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__srv__ApplyTransportFault_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ApplyTransportFault_Response__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
