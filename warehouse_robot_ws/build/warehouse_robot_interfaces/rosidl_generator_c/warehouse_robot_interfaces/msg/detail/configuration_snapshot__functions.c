// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/ConfigurationSnapshot.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/configuration_snapshot__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `snapshot_id`
// Member `schema_version`
// Member `software_version`
// Member `git_commit`
// Member `run_mode`
// Member `profile_name`
// Member `map_id`
// Member `map_checksum`
// Member `configuration_checksum`
// Member `snapshot_path`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__ConfigurationSnapshot__init(warehouse_robot_interfaces__msg__ConfigurationSnapshot * msg)
{
  if (!msg) {
    return false;
  }
  // snapshot_id
  if (!rosidl_runtime_c__String__init(&msg->snapshot_id)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // schema_version
  if (!rosidl_runtime_c__String__init(&msg->schema_version)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // software_version
  if (!rosidl_runtime_c__String__init(&msg->software_version)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // git_commit
  if (!rosidl_runtime_c__String__init(&msg->git_commit)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // run_mode
  if (!rosidl_runtime_c__String__init(&msg->run_mode)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // profile_name
  if (!rosidl_runtime_c__String__init(&msg->profile_name)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // map_id
  if (!rosidl_runtime_c__String__init(&msg->map_id)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // map_checksum
  if (!rosidl_runtime_c__String__init(&msg->map_checksum)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // configuration_checksum
  if (!rosidl_runtime_c__String__init(&msg->configuration_checksum)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // snapshot_path
  if (!rosidl_runtime_c__String__init(&msg->snapshot_path)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(warehouse_robot_interfaces__msg__ConfigurationSnapshot * msg)
{
  if (!msg) {
    return;
  }
  // snapshot_id
  rosidl_runtime_c__String__fini(&msg->snapshot_id);
  // schema_version
  rosidl_runtime_c__String__fini(&msg->schema_version);
  // software_version
  rosidl_runtime_c__String__fini(&msg->software_version);
  // git_commit
  rosidl_runtime_c__String__fini(&msg->git_commit);
  // run_mode
  rosidl_runtime_c__String__fini(&msg->run_mode);
  // profile_name
  rosidl_runtime_c__String__fini(&msg->profile_name);
  // map_id
  rosidl_runtime_c__String__fini(&msg->map_id);
  // map_checksum
  rosidl_runtime_c__String__fini(&msg->map_checksum);
  // configuration_checksum
  rosidl_runtime_c__String__fini(&msg->configuration_checksum);
  // snapshot_path
  rosidl_runtime_c__String__fini(&msg->snapshot_path);
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__ConfigurationSnapshot__are_equal(const warehouse_robot_interfaces__msg__ConfigurationSnapshot * lhs, const warehouse_robot_interfaces__msg__ConfigurationSnapshot * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // snapshot_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->snapshot_id), &(rhs->snapshot_id)))
  {
    return false;
  }
  // schema_version
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->schema_version), &(rhs->schema_version)))
  {
    return false;
  }
  // software_version
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->software_version), &(rhs->software_version)))
  {
    return false;
  }
  // git_commit
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->git_commit), &(rhs->git_commit)))
  {
    return false;
  }
  // run_mode
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->run_mode), &(rhs->run_mode)))
  {
    return false;
  }
  // profile_name
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->profile_name), &(rhs->profile_name)))
  {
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
  // configuration_checksum
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->configuration_checksum), &(rhs->configuration_checksum)))
  {
    return false;
  }
  // snapshot_path
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->snapshot_path), &(rhs->snapshot_path)))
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
warehouse_robot_interfaces__msg__ConfigurationSnapshot__copy(
  const warehouse_robot_interfaces__msg__ConfigurationSnapshot * input,
  warehouse_robot_interfaces__msg__ConfigurationSnapshot * output)
{
  if (!input || !output) {
    return false;
  }
  // snapshot_id
  if (!rosidl_runtime_c__String__copy(
      &(input->snapshot_id), &(output->snapshot_id)))
  {
    return false;
  }
  // schema_version
  if (!rosidl_runtime_c__String__copy(
      &(input->schema_version), &(output->schema_version)))
  {
    return false;
  }
  // software_version
  if (!rosidl_runtime_c__String__copy(
      &(input->software_version), &(output->software_version)))
  {
    return false;
  }
  // git_commit
  if (!rosidl_runtime_c__String__copy(
      &(input->git_commit), &(output->git_commit)))
  {
    return false;
  }
  // run_mode
  if (!rosidl_runtime_c__String__copy(
      &(input->run_mode), &(output->run_mode)))
  {
    return false;
  }
  // profile_name
  if (!rosidl_runtime_c__String__copy(
      &(input->profile_name), &(output->profile_name)))
  {
    return false;
  }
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
  // configuration_checksum
  if (!rosidl_runtime_c__String__copy(
      &(input->configuration_checksum), &(output->configuration_checksum)))
  {
    return false;
  }
  // snapshot_path
  if (!rosidl_runtime_c__String__copy(
      &(input->snapshot_path), &(output->snapshot_path)))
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

warehouse_robot_interfaces__msg__ConfigurationSnapshot *
warehouse_robot_interfaces__msg__ConfigurationSnapshot__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__ConfigurationSnapshot * msg = (warehouse_robot_interfaces__msg__ConfigurationSnapshot *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__ConfigurationSnapshot), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__ConfigurationSnapshot));
  bool success = warehouse_robot_interfaces__msg__ConfigurationSnapshot__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__ConfigurationSnapshot__destroy(warehouse_robot_interfaces__msg__ConfigurationSnapshot * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__init(warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__ConfigurationSnapshot * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__ConfigurationSnapshot *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__ConfigurationSnapshot), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__ConfigurationSnapshot__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__fini(warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * array)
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
      warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence *
warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * array = (warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__destroy(warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__are_equal(const warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * lhs, const warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__ConfigurationSnapshot__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__copy(
  const warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * input,
  warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__ConfigurationSnapshot);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__ConfigurationSnapshot * data =
      (warehouse_robot_interfaces__msg__ConfigurationSnapshot *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__ConfigurationSnapshot__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__ConfigurationSnapshot__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__ConfigurationSnapshot__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
