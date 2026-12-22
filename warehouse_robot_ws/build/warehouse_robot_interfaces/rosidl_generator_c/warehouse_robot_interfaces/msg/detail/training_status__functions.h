// generated from rosidl_generator_c/resource/idl__functions.h.em
// with input from warehouse_robot_interfaces:msg/TrainingStatus.idl
// generated code does not contain a copyright notice

#ifndef WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__FUNCTIONS_H_
#define WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__FUNCTIONS_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stdlib.h>

#include "rosidl_runtime_c/visibility_control.h"
#include "warehouse_robot_interfaces/msg/rosidl_generator_c__visibility_control.h"

#include "warehouse_robot_interfaces/msg/detail/training_status__struct.h"

/// Initialize msg/TrainingStatus message.
/**
 * If the init function is called twice for the same message without
 * calling fini inbetween previously allocated memory will be leaked.
 * \param[in,out] msg The previously allocated message pointer.
 * Fields without a default value will not be initialized by this function.
 * You might want to call memset(msg, 0, sizeof(
 * warehouse_robot_interfaces__msg__TrainingStatus
 * )) before or use
 * warehouse_robot_interfaces__msg__TrainingStatus__create()
 * to allocate and initialize the message.
 * \return true if initialization was successful, otherwise false
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
bool
warehouse_robot_interfaces__msg__TrainingStatus__init(warehouse_robot_interfaces__msg__TrainingStatus * msg);

/// Finalize msg/TrainingStatus message.
/**
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
void
warehouse_robot_interfaces__msg__TrainingStatus__fini(warehouse_robot_interfaces__msg__TrainingStatus * msg);

/// Create msg/TrainingStatus message.
/**
 * It allocates the memory for the message, sets the memory to zero, and
 * calls
 * warehouse_robot_interfaces__msg__TrainingStatus__init().
 * \return The pointer to the initialized message if successful,
 * otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
warehouse_robot_interfaces__msg__TrainingStatus *
warehouse_robot_interfaces__msg__TrainingStatus__create();

/// Destroy msg/TrainingStatus message.
/**
 * It calls
 * warehouse_robot_interfaces__msg__TrainingStatus__fini()
 * and frees the memory of the message.
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
void
warehouse_robot_interfaces__msg__TrainingStatus__destroy(warehouse_robot_interfaces__msg__TrainingStatus * msg);

/// Check for msg/TrainingStatus message equality.
/**
 * \param[in] lhs The message on the left hand size of the equality operator.
 * \param[in] rhs The message on the right hand size of the equality operator.
 * \return true if messages are equal, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
bool
warehouse_robot_interfaces__msg__TrainingStatus__are_equal(const warehouse_robot_interfaces__msg__TrainingStatus * lhs, const warehouse_robot_interfaces__msg__TrainingStatus * rhs);

/// Copy a msg/TrainingStatus message.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source message pointer.
 * \param[out] output The target message pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer is null
 *   or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
bool
warehouse_robot_interfaces__msg__TrainingStatus__copy(
  const warehouse_robot_interfaces__msg__TrainingStatus * input,
  warehouse_robot_interfaces__msg__TrainingStatus * output);

/// Initialize array of msg/TrainingStatus messages.
/**
 * It allocates the memory for the number of elements and calls
 * warehouse_robot_interfaces__msg__TrainingStatus__init()
 * for each element of the array.
 * \param[in,out] array The allocated array pointer.
 * \param[in] size The size / capacity of the array.
 * \return true if initialization was successful, otherwise false
 * If the array pointer is valid and the size is zero it is guaranteed
 # to return true.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
bool
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__init(warehouse_robot_interfaces__msg__TrainingStatus__Sequence * array, size_t size);

/// Finalize array of msg/TrainingStatus messages.
/**
 * It calls
 * warehouse_robot_interfaces__msg__TrainingStatus__fini()
 * for each element of the array and frees the memory for the number of
 * elements.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
void
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__fini(warehouse_robot_interfaces__msg__TrainingStatus__Sequence * array);

/// Create array of msg/TrainingStatus messages.
/**
 * It allocates the memory for the array and calls
 * warehouse_robot_interfaces__msg__TrainingStatus__Sequence__init().
 * \param[in] size The size / capacity of the array.
 * \return The pointer to the initialized array if successful, otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
warehouse_robot_interfaces__msg__TrainingStatus__Sequence *
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__create(size_t size);

/// Destroy array of msg/TrainingStatus messages.
/**
 * It calls
 * warehouse_robot_interfaces__msg__TrainingStatus__Sequence__fini()
 * on the array,
 * and frees the memory of the array.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
void
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__destroy(warehouse_robot_interfaces__msg__TrainingStatus__Sequence * array);

/// Check for msg/TrainingStatus message array equality.
/**
 * \param[in] lhs The message array on the left hand size of the equality operator.
 * \param[in] rhs The message array on the right hand size of the equality operator.
 * \return true if message arrays are equal in size and content, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
bool
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__are_equal(const warehouse_robot_interfaces__msg__TrainingStatus__Sequence * lhs, const warehouse_robot_interfaces__msg__TrainingStatus__Sequence * rhs);

/// Copy an array of msg/TrainingStatus messages.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source array pointer.
 * \param[out] output The target array pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer
 *   is null or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_warehouse_robot_interfaces
bool
warehouse_robot_interfaces__msg__TrainingStatus__Sequence__copy(
  const warehouse_robot_interfaces__msg__TrainingStatus__Sequence * input,
  warehouse_robot_interfaces__msg__TrainingStatus__Sequence * output);

#ifdef __cplusplus
}
#endif

#endif  // WAREHOUSE_ROBOT_INTERFACES__MSG__DETAIL__TRAINING_STATUS__FUNCTIONS_H_
