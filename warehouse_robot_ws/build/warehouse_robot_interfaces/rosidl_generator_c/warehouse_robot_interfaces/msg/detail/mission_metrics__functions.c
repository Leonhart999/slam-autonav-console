// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from warehouse_robot_interfaces:msg/MissionMetrics.idl
// generated code does not contain a copyright notice
#include "warehouse_robot_interfaces/msg/detail/mission_metrics__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `mission_id`
// Member `final_state`
// Member `scenario_name`
// Member `map_id`
// Member `map_checksum`
// Member `configuration_id`
// Member `configuration_checksum`
// Member `run_mode`
// Member `hardware_profile`
#include "rosidl_runtime_c/string_functions.h"
// Member `stamp`
#include "builtin_interfaces/msg/detail/time__functions.h"

bool
warehouse_robot_interfaces__msg__MissionMetrics__init(warehouse_robot_interfaces__msg__MissionMetrics * msg)
{
  if (!msg) {
    return false;
  }
  // mission_id
  if (!rosidl_runtime_c__String__init(&msg->mission_id)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // final_state
  if (!rosidl_runtime_c__String__init(&msg->final_state)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // error_code
  // duration_sec
  // distance_m
  // safety_event_count
  // retry_count
  // scenario_name
  if (!rosidl_runtime_c__String__init(&msg->scenario_name)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // map_id
  if (!rosidl_runtime_c__String__init(&msg->map_id)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // map_checksum
  if (!rosidl_runtime_c__String__init(&msg->map_checksum)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // configuration_id
  if (!rosidl_runtime_c__String__init(&msg->configuration_id)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // configuration_checksum
  if (!rosidl_runtime_c__String__init(&msg->configuration_checksum)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // run_mode
  if (!rosidl_runtime_c__String__init(&msg->run_mode)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // hardware_profile
  if (!rosidl_runtime_c__String__init(&msg->hardware_profile)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  // recovery_count
  // fault_seed
  // transport_dropped_count
  // stamp
  if (!builtin_interfaces__msg__Time__init(&msg->stamp)) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
    return false;
  }
  return true;
}

void
warehouse_robot_interfaces__msg__MissionMetrics__fini(warehouse_robot_interfaces__msg__MissionMetrics * msg)
{
  if (!msg) {
    return;
  }
  // mission_id
  rosidl_runtime_c__String__fini(&msg->mission_id);
  // final_state
  rosidl_runtime_c__String__fini(&msg->final_state);
  // error_code
  // duration_sec
  // distance_m
  // safety_event_count
  // retry_count
  // scenario_name
  rosidl_runtime_c__String__fini(&msg->scenario_name);
  // map_id
  rosidl_runtime_c__String__fini(&msg->map_id);
  // map_checksum
  rosidl_runtime_c__String__fini(&msg->map_checksum);
  // configuration_id
  rosidl_runtime_c__String__fini(&msg->configuration_id);
  // configuration_checksum
  rosidl_runtime_c__String__fini(&msg->configuration_checksum);
  // run_mode
  rosidl_runtime_c__String__fini(&msg->run_mode);
  // hardware_profile
  rosidl_runtime_c__String__fini(&msg->hardware_profile);
  // recovery_count
  // fault_seed
  // transport_dropped_count
  // stamp
  builtin_interfaces__msg__Time__fini(&msg->stamp);
}

bool
warehouse_robot_interfaces__msg__MissionMetrics__are_equal(const warehouse_robot_interfaces__msg__MissionMetrics * lhs, const warehouse_robot_interfaces__msg__MissionMetrics * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // mission_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->mission_id), &(rhs->mission_id)))
  {
    return false;
  }
  // final_state
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->final_state), &(rhs->final_state)))
  {
    return false;
  }
  // error_code
  if (lhs->error_code != rhs->error_code) {
    return false;
  }
  // duration_sec
  if (lhs->duration_sec != rhs->duration_sec) {
    return false;
  }
  // distance_m
  if (lhs->distance_m != rhs->distance_m) {
    return false;
  }
  // safety_event_count
  if (lhs->safety_event_count != rhs->safety_event_count) {
    return false;
  }
  // retry_count
  if (lhs->retry_count != rhs->retry_count) {
    return false;
  }
  // scenario_name
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->scenario_name), &(rhs->scenario_name)))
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
  // configuration_id
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->configuration_id), &(rhs->configuration_id)))
  {
    return false;
  }
  // configuration_checksum
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->configuration_checksum), &(rhs->configuration_checksum)))
  {
    return false;
  }
  // run_mode
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->run_mode), &(rhs->run_mode)))
  {
    return false;
  }
  // hardware_profile
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->hardware_profile), &(rhs->hardware_profile)))
  {
    return false;
  }
  // recovery_count
  if (lhs->recovery_count != rhs->recovery_count) {
    return false;
  }
  // fault_seed
  if (lhs->fault_seed != rhs->fault_seed) {
    return false;
  }
  // transport_dropped_count
  if (lhs->transport_dropped_count != rhs->transport_dropped_count) {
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
warehouse_robot_interfaces__msg__MissionMetrics__copy(
  const warehouse_robot_interfaces__msg__MissionMetrics * input,
  warehouse_robot_interfaces__msg__MissionMetrics * output)
{
  if (!input || !output) {
    return false;
  }
  // mission_id
  if (!rosidl_runtime_c__String__copy(
      &(input->mission_id), &(output->mission_id)))
  {
    return false;
  }
  // final_state
  if (!rosidl_runtime_c__String__copy(
      &(input->final_state), &(output->final_state)))
  {
    return false;
  }
  // error_code
  output->error_code = input->error_code;
  // duration_sec
  output->duration_sec = input->duration_sec;
  // distance_m
  output->distance_m = input->distance_m;
  // safety_event_count
  output->safety_event_count = input->safety_event_count;
  // retry_count
  output->retry_count = input->retry_count;
  // scenario_name
  if (!rosidl_runtime_c__String__copy(
      &(input->scenario_name), &(output->scenario_name)))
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
  // configuration_id
  if (!rosidl_runtime_c__String__copy(
      &(input->configuration_id), &(output->configuration_id)))
  {
    return false;
  }
  // configuration_checksum
  if (!rosidl_runtime_c__String__copy(
      &(input->configuration_checksum), &(output->configuration_checksum)))
  {
    return false;
  }
  // run_mode
  if (!rosidl_runtime_c__String__copy(
      &(input->run_mode), &(output->run_mode)))
  {
    return false;
  }
  // hardware_profile
  if (!rosidl_runtime_c__String__copy(
      &(input->hardware_profile), &(output->hardware_profile)))
  {
    return false;
  }
  // recovery_count
  output->recovery_count = input->recovery_count;
  // fault_seed
  output->fault_seed = input->fault_seed;
  // transport_dropped_count
  output->transport_dropped_count = input->transport_dropped_count;
  // stamp
  if (!builtin_interfaces__msg__Time__copy(
      &(input->stamp), &(output->stamp)))
  {
    return false;
  }
  return true;
}

warehouse_robot_interfaces__msg__MissionMetrics *
warehouse_robot_interfaces__msg__MissionMetrics__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__MissionMetrics * msg = (warehouse_robot_interfaces__msg__MissionMetrics *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__MissionMetrics), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(warehouse_robot_interfaces__msg__MissionMetrics));
  bool success = warehouse_robot_interfaces__msg__MissionMetrics__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
warehouse_robot_interfaces__msg__MissionMetrics__destroy(warehouse_robot_interfaces__msg__MissionMetrics * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    warehouse_robot_interfaces__msg__MissionMetrics__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
warehouse_robot_interfaces__msg__MissionMetrics__Sequence__init(warehouse_robot_interfaces__msg__MissionMetrics__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__MissionMetrics * data = NULL;

  if (size) {
    data = (warehouse_robot_interfaces__msg__MissionMetrics *)allocator.zero_allocate(size, sizeof(warehouse_robot_interfaces__msg__MissionMetrics), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = warehouse_robot_interfaces__msg__MissionMetrics__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        warehouse_robot_interfaces__msg__MissionMetrics__fini(&data[i - 1]);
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
warehouse_robot_interfaces__msg__MissionMetrics__Sequence__fini(warehouse_robot_interfaces__msg__MissionMetrics__Sequence * array)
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
      warehouse_robot_interfaces__msg__MissionMetrics__fini(&array->data[i]);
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

warehouse_robot_interfaces__msg__MissionMetrics__Sequence *
warehouse_robot_interfaces__msg__MissionMetrics__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  warehouse_robot_interfaces__msg__MissionMetrics__Sequence * array = (warehouse_robot_interfaces__msg__MissionMetrics__Sequence *)allocator.allocate(sizeof(warehouse_robot_interfaces__msg__MissionMetrics__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = warehouse_robot_interfaces__msg__MissionMetrics__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
warehouse_robot_interfaces__msg__MissionMetrics__Sequence__destroy(warehouse_robot_interfaces__msg__MissionMetrics__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    warehouse_robot_interfaces__msg__MissionMetrics__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
warehouse_robot_interfaces__msg__MissionMetrics__Sequence__are_equal(const warehouse_robot_interfaces__msg__MissionMetrics__Sequence * lhs, const warehouse_robot_interfaces__msg__MissionMetrics__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!warehouse_robot_interfaces__msg__MissionMetrics__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
warehouse_robot_interfaces__msg__MissionMetrics__Sequence__copy(
  const warehouse_robot_interfaces__msg__MissionMetrics__Sequence * input,
  warehouse_robot_interfaces__msg__MissionMetrics__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(warehouse_robot_interfaces__msg__MissionMetrics);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    warehouse_robot_interfaces__msg__MissionMetrics * data =
      (warehouse_robot_interfaces__msg__MissionMetrics *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!warehouse_robot_interfaces__msg__MissionMetrics__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          warehouse_robot_interfaces__msg__MissionMetrics__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!warehouse_robot_interfaces__msg__MissionMetrics__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
