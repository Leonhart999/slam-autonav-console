// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:srv/CaptureConfiguration.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/srv/detail/capture_configuration__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

// Include directives for member types
// Member `reason`
// Member `output_dir`
#include "rosidl_runtime_c/string_functions.h"

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__init(warehouse_robot_interfaces__srv__CaptureConfiguration_Request * msg)
{
  if (!msg) {
    return false;
  }
  // reason
  if (!rosidl_runtime_c__String__init(&msg->reason)) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Request__fini(msg);
    return false;
  }
  // output_dir
  if (!rosidl_runtime_c__String__init(&msg->output_dir)) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Request__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__fini(warehouse_robot_interfaces__srv__CaptureConfiguration_Request * msg)
{
  if (!msg) {
    return;
  }
  // reason
  rosidl_runtime_c__String__fini(&msg->reason);
  // output_dir
  rosidl_runtime_c__String__fini(&msg->output_dir);
}

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__are_equal(const warehouse_robot_interfaces__srv__CaptureConfiguration_Request * lhs, const warehouse_robot_interfaces__srv__CaptureConfiguration_Request * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // reason
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->reason), &(rhs->reason)))
  {
    return false;
  }
  // output_dir
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->output_dir), &(rhs->output_dir)))
  {
    return false;
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__copy(
  const warehouse_robot_interfaces__srv__CaptureConfiguration_Request * input,
  warehouse_robot_interfaces__srv__CaptureConfiguration_Request * output)
{
  if (!input || !output) {
    return false;
  }
  // reason
  if (!rosidl_runtime_c__String__copy(
      &(input->reason), &(output->reason)))
  {
    return false;
  }
  // output_dir
  if (!rosidl_runtime_c__String__copy(
      &(input->output_dir), &(output->output_dir)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__srv__CaptureConfiguration_Request *
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__CaptureConfiguration_Request * msg = (warehouse_robot_interfaces__srv__CaptureConfiguration_Request *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Request));
  bool success = warehouse_robot_interfaces__srv__CaptureConfiguration_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__destroy(warehouse_robot_interfaces__srv__CaptureConfiguration_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__init(warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__CaptureConfiguration_Request * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__srv__CaptureConfiguration_Request *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__srv__CaptureConfiguration_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__srv__CaptureConfiguration_Request__fini(&data[i - 1]);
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
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__fini(warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * array)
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
      warehouse_robot_interfaces__srv__CaptureConfiguration_Request__fini(&array->data[i]);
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

warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence *
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * array = (warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__destroy(warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__are_equal(const warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * lhs, const warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__srv__CaptureConfiguration_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__copy(
  const warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * input,
  warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__srv__CaptureConfiguration_Request * data =
      (warehouse_robot_interfaces__srv__CaptureConfiguration_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__srv__CaptureConfiguration_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__srv__CaptureConfiguration_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__srv__CaptureConfiguration_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


// Include directives for member types
// Member `snapshot_id`
// Member `snapshot_path`
// Member `configuration_checksum`
// Member `message`
// already included above
// #include "rosidl_runtime_c/string_functions.h"

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__init(warehouse_robot_interfaces__srv__CaptureConfiguration_Response * msg)
{
  if (!msg) {
    return false;
  }
  // success
  // snapshot_id
  if (!rosidl_runtime_c__String__init(&msg->snapshot_id)) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(msg);
    return false;
  }
  // snapshot_path
  if (!rosidl_runtime_c__String__init(&msg->snapshot_path)) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(msg);
    return false;
  }
  // configuration_checksum
  if (!rosidl_runtime_c__String__init(&msg->configuration_checksum)) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(msg);
    return false;
  }
  // message
  if (!rosidl_runtime_c__String__init(&msg->message)) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(warehouse_robot_interfaces__srv__CaptureConfiguration_Response * msg)
{
  if (!msg) {
    return;
  }
  // success
  // snapshot_id
  rosidl_runtime_c__String__fini(&msg->snapshot_id);
  // snapshot_path
  rosidl_runtime_c__String__fini(&msg->snapshot_path);
  // configuration_checksum
  rosidl_runtime_c__String__fini(&msg->configuration_checksum);
  // message
  rosidl_runtime_c__String__fini(&msg->message);
}

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__are_equal(const warehouse_robot_interfaces__srv__CaptureConfiguration_Response * lhs, const warehouse_robot_interfaces__srv__CaptureConfiguration_Response * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // success
  if (lhs->success != rhs->success) {
    return false;
  }
  // snapshot_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->snapshot_id), &(rhs->snapshot_id)))
  {
    return false;
  }
  // snapshot_path
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->snapshot_path), &(rhs->snapshot_path)))
  {
    return false;
  }
  // configuration_checksum
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->configuration_checksum), &(rhs->configuration_checksum)))
  {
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
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__copy(
  const warehouse_robot_interfaces__srv__CaptureConfiguration_Response * input,
  warehouse_robot_interfaces__srv__CaptureConfiguration_Response * output)
{
  if (!input || !output) {
    return false;
  }
  // success
  output->success = input->success;
  // snapshot_id
  if (!rosidl_runtime_c__String__copy(
      &(input->snapshot_id), &(output->snapshot_id)))
  {
    return false;
  }
  // snapshot_path
  if (!rosidl_runtime_c__String__copy(
      &(input->snapshot_path), &(output->snapshot_path)))
  {
    return false;
  }
  // configuration_checksum
  if (!rosidl_runtime_c__String__copy(
      &(input->configuration_checksum), &(output->configuration_checksum)))
  {
    return false;
  }
  // message
  if (!rosidl_runtime_c__String__copy(
      &(input->message), &(output->message)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__srv__CaptureConfiguration_Response *
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__CaptureConfiguration_Response * msg = (warehouse_robot_interfaces__srv__CaptureConfiguration_Response *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Response));
  bool success = warehouse_robot_interfaces__srv__CaptureConfiguration_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__destroy(warehouse_robot_interfaces__srv__CaptureConfiguration_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__init(warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__CaptureConfiguration_Response * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__srv__CaptureConfiguration_Response *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__srv__CaptureConfiguration_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(&data[i - 1]);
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
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__fini(warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * array)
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
      warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(&array->data[i]);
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

warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence *
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * array = (warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__destroy(warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__are_equal(const warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * lhs, const warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__srv__CaptureConfiguration_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__copy(
  const warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * input,
  warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__srv__CaptureConfiguration_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__srv__CaptureConfiguration_Response * data =
      (warehouse_robot_interfaces__srv__CaptureConfiguration_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__srv__CaptureConfiguration_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__srv__CaptureConfiguration_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__srv__CaptureConfiguration_Response__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
