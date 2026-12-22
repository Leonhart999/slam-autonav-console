// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/TrainingStatus.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/training_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `experiment_id`
// Member `experiment_name`
// Member `state_label`
// Member `current_step`
// Member `result_path`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__TrainingStatus__init(warehouse_robot_interfaces__msg__TrainingStatus * msg)
{
  if (!msg) {
    return false;
  }
  // experiment_id
  if (!rosidl_runtime_c__String__init(&msg->experiment_id)) {
    warehouse_robot_interfaces__msg__TrainingStatus__fini(msg);
    return false;
  }
  // experiment_name
  if (!rosidl_runtime_c__String__init(&msg->experiment_name)) {
    warehouse_robot_interfaces__msg__TrainingStatus__fini(msg);
    return false;
  }
  // state
  // state_label
  if (!rosidl_runtime_c__String__init(&msg->state_label)) {
    warehouse_robot_interfaces__msg__TrainingStatus__fini(msg);
    return false;
  }
  // current_step
  if (!rosidl_runtime_c__String__init(&msg->current_step)) {
    warehouse_robot_interfaces__msg__TrainingStatus__fini(msg);
    return false;
  }
  // progress
  // score
  // result_path
  if (!rosidl_runtime_c__String__init(&msg->result_path)) {
    warehouse_robot_interfaces__msg__TrainingStatus__fini(msg);
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__TrainingStatus__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__TrainingStatus__fini(warehouse_robot_interfaces__msg__TrainingStatus * msg)
{
  if (!msg) {
    return;
  }
  // experiment_id
  rosidl_runtime_c__String__fini(&msg->experiment_id);
  // experiment_name
  rosidl_runtime_c__String__fini(&msg->experiment_name);
  // state
  // state_label
  rosidl_runtime_c__String__fini(&msg->state_label);
  // current_step
  rosidl_runtime_c__String__fini(&msg->current_step);
  // progress
  // score
  // result_path
  rosidl_runtime_c__String__fini(&msg->result_path);
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__TrainingStatus__are_equal(const warehouse_robot_interfaces__msg__TrainingStatus * lhs, const warehouse_robot_interfaces__msg__TrainingStatus * rhs)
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
  // experiment_name
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->experiment_name), &(rhs->experiment_name)))
  {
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
  // current_step
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->current_step), &(rhs->current_step)))
  {
    return false;
  }
  // progress
  if (lhs->progress != rhs->progress) {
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
  // stamp
  if (!builtin_interfaces__msg__Time__are_equal(
      &(lhs->stamp), &(rhs->stamp)))
  {
    return false;
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__TrainingStatus__copy(
  const warehouse_robot_interfaces__msg__TrainingStatus * input,
  warehouse_robot_interfaces__msg__TrainingStatus * output)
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
  // experiment_name
  if (!rosidl_runtime_c__String__copy(
      &(input->experiment_name), &(output->experiment_name)))
  {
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
  // current_step
  if (!rosidl_runtime_c__String__copy(
      &(input->current_step), &(output->current_step)))
  {
    return false;
  }
  // progress
  output->progress = input->progress;
  // score
  output->score = input->score;
  // result_path
  if (!rosidl_runtime_c__String__copy(
      &(input->result_path), &(output->result_path)))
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

warehouse_robot_interfaces__msg__TrainingStatus *
warehouse_robot_interfaces__msg__TrainingStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__TrainingStatus * msg = (warehouse_robot_interfaces__msg__TrainingStatus *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__TrainingStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__TrainingStatus));
  bool success = warehouse_robot_interfaces__msg__TrainingStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__TrainingStatus__destroy(warehouse_robot_interfaces__msg__TrainingStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__TrainingStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__init(warehouse_robot_interfaces__msg__TrainingStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__TrainingStatus * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__TrainingStatus *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__TrainingStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__TrainingStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__TrainingStatus__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__fini(warehouse_robot_interfaces__msg__TrainingStatus__Sequence * array)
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
      warehouse_robot_interfaces__msg__TrainingStatus__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__TrainingStatus__Sequence *
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__TrainingStatus__Sequence * array = (warehouse_robot_interfaces__msg__TrainingStatus__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__TrainingStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__TrainingStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__destroy(warehouse_robot_interfaces__msg__TrainingStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__TrainingStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__TrainingStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__TrainingStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__TrainingStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__TrainingStatus__Sequence * input,
  warehouse_robot_interfaces__msg__TrainingStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__TrainingStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__TrainingStatus * data =
      (warehouse_robot_interfaces__msg__TrainingStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__TrainingStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__TrainingStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__TrainingStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
