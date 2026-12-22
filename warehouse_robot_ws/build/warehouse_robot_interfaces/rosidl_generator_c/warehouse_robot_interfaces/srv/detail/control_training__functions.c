// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:srv/ControlTraining.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/srv/detail/control_training__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

// Include directives for member types
// Member `experiment_id`
// Member `student_id`
// Member `class_batch`
// Member `evidence_json`
// Member `output_dir`
#include "rosidl_runtime_c/string_functions.h"

bool
warehouse_robot_interfaces__srv__ControlTraining_Request__init(warehouse_robot_interfaces__srv__ControlTraining_Request * msg)
{
  if (!msg) {
    return false;
  }
  // experiment_id
  if (!rosidl_runtime_c__String__init(&msg->experiment_id)) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__fini(msg);
    return false;
  }
  // command
  // student_id
  if (!rosidl_runtime_c__String__init(&msg->student_id)) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__fini(msg);
    return false;
  }
  // class_batch
  if (!rosidl_runtime_c__String__init(&msg->class_batch)) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__fini(msg);
    return false;
  }
  // evidence_json
  if (!rosidl_runtime_c__String__init(&msg->evidence_json)) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__fini(msg);
    return false;
  }
  // output_dir
  if (!rosidl_runtime_c__String__init(&msg->output_dir)) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__srv__ControlTraining_Request__fini(warehouse_robot_interfaces__srv__ControlTraining_Request * msg)
{
  if (!msg) {
    return;
  }
  // experiment_id
  rosidl_runtime_c__String__fini(&msg->experiment_id);
  // command
  // student_id
  rosidl_runtime_c__String__fini(&msg->student_id);
  // class_batch
  rosidl_runtime_c__String__fini(&msg->class_batch);
  // evidence_json
  rosidl_runtime_c__String__fini(&msg->evidence_json);
  // output_dir
  rosidl_runtime_c__String__fini(&msg->output_dir);
}

bool
warehouse_robot_interfaces__srv__ControlTraining_Request__are_equal(const warehouse_robot_interfaces__srv__ControlTraining_Request * lhs, const warehouse_robot_interfaces__srv__ControlTraining_Request * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // experiment_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->experiment_id), &(rhs->experiment_id)))
  {
    return false;
  }
  // command
  if (lhs->command != rhs->command) {
    return false;
  }
  // student_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->student_id), &(rhs->student_id)))
  {
    return false;
  }
  // class_batch
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->class_batch), &(rhs->class_batch)))
  {
    return false;
  }
  // evidence_json
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->evidence_json), &(rhs->evidence_json)))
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
warehouse_robot_interfaces__srv__ControlTraining_Request__copy(
  const warehouse_robot_interfaces__srv__ControlTraining_Request * input,
  warehouse_robot_interfaces__srv__ControlTraining_Request * output)
{
  if (!input || !output) {
    return false;
  }
  // experiment_id
  if (!rosidl_runtime_c__String__copy(
      &(input->experiment_id), &(output->experiment_id)))
  {
    return false;
  }
  // command
  output->command = input->command;
  // student_id
  if (!rosidl_runtime_c__String__copy(
      &(input->student_id), &(output->student_id)))
  {
    return false;
  }
  // class_batch
  if (!rosidl_runtime_c__String__copy(
      &(input->class_batch), &(output->class_batch)))
  {
    return false;
  }
  // evidence_json
  if (!rosidl_runtime_c__String__copy(
      &(input->evidence_json), &(output->evidence_json)))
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

warehouse_robot_interfaces__srv__ControlTraining_Request *
warehouse_robot_interfaces__srv__ControlTraining_Request__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ControlTraining_Request * msg = (warehouse_robot_interfaces__srv__ControlTraining_Request *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ControlTraining_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__srv__ControlTraining_Request));
  bool success = warehouse_robot_interfaces__srv__ControlTraining_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__srv__ControlTraining_Request__destroy(warehouse_robot_interfaces__srv__ControlTraining_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__init(warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ControlTraining_Request * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__srv__ControlTraining_Request *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__srv__ControlTraining_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__srv__ControlTraining_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__srv__ControlTraining_Request__fini(&data[i - 1]);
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
warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__fini(warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * array)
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
      warehouse_robot_interfaces__srv__ControlTraining_Request__fini(&array->data[i]);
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

warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence *
warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * array = (warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__destroy(warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__are_equal(const warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * lhs, const warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ControlTraining_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__copy(
  const warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * input,
  warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__srv__ControlTraining_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__srv__ControlTraining_Request * data =
      (warehouse_robot_interfaces__srv__ControlTraining_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__srv__ControlTraining_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__srv__ControlTraining_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ControlTraining_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


// Include directives for member types
// Member `result_path`
// Member `message`
// already included above
// #include "rosidl_runtime_c/string_functions.h"

bool
warehouse_robot_interfaces__srv__ControlTraining_Response__init(warehouse_robot_interfaces__srv__ControlTraining_Response * msg)
{
  if (!msg) {
    return false;
  }
  // accepted
  // state
  // score
  // result_path
  if (!rosidl_runtime_c__String__init(&msg->result_path)) {
    warehouse_robot_interfaces__srv__ControlTraining_Response__fini(msg);
    return false;
  }
  // message
  if (!rosidl_runtime_c__String__init(&msg->message)) {
    warehouse_robot_interfaces__srv__ControlTraining_Response__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__srv__ControlTraining_Response__fini(warehouse_robot_interfaces__srv__ControlTraining_Response * msg)
{
  if (!msg) {
    return;
  }
  // accepted
  // state
  // score
  // result_path
  rosidl_runtime_c__String__fini(&msg->result_path);
  // message
  rosidl_runtime_c__String__fini(&msg->message);
}

bool
warehouse_robot_interfaces__srv__ControlTraining_Response__are_equal(const warehouse_robot_interfaces__srv__ControlTraining_Response * lhs, const warehouse_robot_interfaces__srv__ControlTraining_Response * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // accepted
  if (lhs->accepted != rhs->accepted) {
    return false;
  }
  // state
  if (lhs->state != rhs->state) {
    return false;
  }
  // score
  if (lhs->score != rhs->score) {
    return false;
  }
  // result_path
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->result_path), &(rhs->result_path)))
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
warehouse_robot_interfaces__srv__ControlTraining_Response__copy(
  const warehouse_robot_interfaces__srv__ControlTraining_Response * input,
  warehouse_robot_interfaces__srv__ControlTraining_Response * output)
{
  if (!input || !output) {
    return false;
  }
  // accepted
  output->accepted = input->accepted;
  // state
  output->state = input->state;
  // score
  output->score = input->score;
  // result_path
  if (!rosidl_runtime_c__String__copy(
      &(input->result_path), &(output->result_path)))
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

warehouse_robot_interfaces__srv__ControlTraining_Response *
warehouse_robot_interfaces__srv__ControlTraining_Response__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ControlTraining_Response * msg = (warehouse_robot_interfaces__srv__ControlTraining_Response *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ControlTraining_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__srv__ControlTraining_Response));
  bool success = warehouse_robot_interfaces__srv__ControlTraining_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__srv__ControlTraining_Response__destroy(warehouse_robot_interfaces__srv__ControlTraining_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__srv__ControlTraining_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__init(warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ControlTraining_Response * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__srv__ControlTraining_Response *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__srv__ControlTraining_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__srv__ControlTraining_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__srv__ControlTraining_Response__fini(&data[i - 1]);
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
warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__fini(warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * array)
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
      warehouse_robot_interfaces__srv__ControlTraining_Response__fini(&array->data[i]);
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

warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence *
warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * array = (warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__destroy(warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__are_equal(const warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * lhs, const warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ControlTraining_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__copy(
  const warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * input,
  warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__srv__ControlTraining_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__srv__ControlTraining_Response * data =
      (warehouse_robot_interfaces__srv__ControlTraining_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__srv__ControlTraining_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__srv__ControlTraining_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__srv__ControlTraining_Response__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
