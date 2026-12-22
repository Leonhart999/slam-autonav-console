// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from warehouse_robot_interfaces:msg/LocalizationStatus.idl
// generated code does not contain a copyright notice
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <Python.h>
#include <stdbool.h>
#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-function"
#endif
#include "numpy/ndarrayobject.h"
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif
#include "rosidl_runtime_c/visibility_control.h"
#include "warehouse_robot_interfaces/msg/detail/localization_status__struct.h"
#include "warehouse_robot_interfaces/msg/detail/localization_status__functions.h"

#include "rosidl_runtime_c/string.h"
#include "rosidl_runtime_c/string_functions.h"

ROSIDL_GENERATOR_C_IMPORT
bool builtin_interfaces__msg__time__convert_from_py(PyObject * _pymsg, void * _ros_message);
ROSIDL_GENERATOR_C_IMPORT
PyObject * builtin_interfaces__msg__time__convert_to_py(void * raw_ros_message);

ROSIDL_GENERATOR_C_EXPORT
bool warehouse_robot_interfaces__msg__localization_status__convert_from_py(PyObject * _pymsg, void * _ros_message)
{
  // check that the passed message is of the expected Python class
  {
    char full_classname_dest[71];
    {
      char * class_name = NULL;
      char * module_name = NULL;
      {
        PyObject * class_attr = PyObject_GetAttrString(_pymsg, "__class__");
        if (class_attr) {
          PyObject * name_attr = PyObject_GetAttrString(class_attr, "__name__");
          if (name_attr) {
            class_name = (char *)PyUnicode_1BYTE_DATA(name_attr);
            Py_DECREF(name_attr);
          }
          PyObject * module_attr = PyObject_GetAttrString(class_attr, "__module__");
          if (module_attr) {
            module_name = (char *)PyUnicode_1BYTE_DATA(module_attr);
            Py_DECREF(module_attr);
          }
          Py_DECREF(class_attr);
        }
      }
      if (!class_name || !module_name) {
        return false;
      }
      snprintf(full_classname_dest, sizeof(full_classname_dest), "%s.%s", module_name, class_name);
    }
    assert(strncmp("warehouse_robot_interfaces.msg._localization_status.LocalizationStatus", full_classname_dest, 70) == 0);
  }
  warehouse_robot_interfaces__msg__LocalizationStatus * ros_message = _ros_message;
  {  // localized
    PyObject * field = PyObject_GetAttrString(_pymsg, "localized");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->localized = (Py_True == field);
    Py_DECREF(field);
  }
  {  // state
    PyObject * field = PyObject_GetAttrString(_pymsg, "state");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->state = (uint8_t)PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // state_label
    PyObject * field = PyObject_GetAttrString(_pymsg, "state_label");
    if (!field) {
      return false;
    }
    assert(PyUnicode_Check(field));
    PyObject * encoded_field = PyUnicode_AsUTF8String(field);
    if (!encoded_field) {
      Py_DECREF(field);
      return false;
    }
    rosidl_runtime_c__String__assign(&ros_message->state_label, PyBytes_AS_STRING(encoded_field));
    Py_DECREF(encoded_field);
    Py_DECREF(field);
  }
  {  // position_variance
    PyObject * field = PyObject_GetAttrString(_pymsg, "position_variance");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->position_variance = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // yaw_variance
    PyObject * field = PyObject_GetAttrString(_pymsg, "yaw_variance");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->yaw_variance = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // data_age_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "data_age_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->data_age_sec = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // map_id
    PyObject * field = PyObject_GetAttrString(_pymsg, "map_id");
    if (!field) {
      return false;
    }
    assert(PyUnicode_Check(field));
    PyObject * encoded_field = PyUnicode_AsUTF8String(field);
    if (!encoded_field) {
      Py_DECREF(field);
      return false;
    }
    rosidl_runtime_c__String__assign(&ros_message->map_id, PyBytes_AS_STRING(encoded_field));
    Py_DECREF(encoded_field);
    Py_DECREF(field);
  }
  {  // map_checksum
    PyObject * field = PyObject_GetAttrString(_pymsg, "map_checksum");
    if (!field) {
      return false;
    }
    assert(PyUnicode_Check(field));
    PyObject * encoded_field = PyUnicode_AsUTF8String(field);
    if (!encoded_field) {
      Py_DECREF(field);
      return false;
    }
    rosidl_runtime_c__String__assign(&ros_message->map_checksum, PyBytes_AS_STRING(encoded_field));
    Py_DECREF(encoded_field);
    Py_DECREF(field);
  }
  {  // stamp
    PyObject * field = PyObject_GetAttrString(_pymsg, "stamp");
    if (!field) {
      return false;
    }
    if (!builtin_interfaces__msg__time__convert_from_py(field, &ros_message->stamp)) {
      Py_DECREF(field);
      return false;
    }
    Py_DECREF(field);
  }

  return true;
}

ROSIDL_GENERATOR_C_EXPORT
PyObject * warehouse_robot_interfaces__msg__localization_status__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of LocalizationStatus */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("warehouse_robot_interfaces.msg._localization_status");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "LocalizationStatus");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  warehouse_robot_interfaces__msg__LocalizationStatus * ros_message = (warehouse_robot_interfaces__msg__LocalizationStatus *)raw_ros_message;
  {  // localized
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->localized ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "localized", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // state
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->state);
    {
      int rc = PyObject_SetAttrString(_pymessage, "state", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // state_label
    PyObject * field = NULL;
    field = PyUnicode_DecodeUTF8(
      ros_message->state_label.data,
      strlen(ros_message->state_label.data),
      "replace");
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "state_label", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // position_variance
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->position_variance);
    {
      int rc = PyObject_SetAttrString(_pymessage, "position_variance", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // yaw_variance
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->yaw_variance);
    {
      int rc = PyObject_SetAttrString(_pymessage, "yaw_variance", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // data_age_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->data_age_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "data_age_sec", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // map_id
    PyObject * field = NULL;
    field = PyUnicode_DecodeUTF8(
      ros_message->map_id.data,
      strlen(ros_message->map_id.data),
      "replace");
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "map_id", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // map_checksum
    PyObject * field = NULL;
    field = PyUnicode_DecodeUTF8(
      ros_message->map_checksum.data,
      strlen(ros_message->map_checksum.data),
      "replace");
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "map_checksum", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // stamp
    PyObject * field = NULL;
    field = builtin_interfaces__msg__time__convert_to_py(&ros_message->stamp);
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "stamp", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }

  // ownership of _pymessage is transferred to the caller
  return _pymessage;
}
