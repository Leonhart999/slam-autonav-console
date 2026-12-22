// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from warehouse_robot_interfaces:msg/SafetyStatus.idl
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
#include "warehouse_robot_interfaces/msg/detail/safety_status__struct.h"
#include "warehouse_robot_interfaces/msg/detail/safety_status__functions.h"

#include "rosidl_runtime_c/string.h"
#include "rosidl_runtime_c/string_functions.h"

ROSIDL_GENERATOR_C_IMPORT
bool builtin_interfaces__msg__time__convert_from_py(PyObject * _pymsg, void * _ros_message);
ROSIDL_GENERATOR_C_IMPORT
PyObject * builtin_interfaces__msg__time__convert_to_py(void * raw_ros_message);

ROSIDL_GENERATOR_C_EXPORT
bool warehouse_robot_interfaces__msg__safety_status__convert_from_py(PyObject * _pymsg, void * _ros_message)
{
  // check that the passed message is of the expected Python class
  {
    char full_classname_dest[59];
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
    assert(strncmp("warehouse_robot_interfaces.msg._safety_status.SafetyStatus", full_classname_dest, 58) == 0);
  }
  warehouse_robot_interfaces__msg__SafetyStatus * ros_message = _ros_message;
  {  // command_allowed
    PyObject * field = PyObject_GetAttrString(_pymsg, "command_allowed");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->command_allowed = (Py_True == field);
    Py_DECREF(field);
  }
  {  // latched
    PyObject * field = PyObject_GetAttrString(_pymsg, "latched");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->latched = (Py_True == field);
    Py_DECREF(field);
  }
  {  // reason
    PyObject * field = PyObject_GetAttrString(_pymsg, "reason");
    if (!field) {
      return false;
    }
    assert(PyUnicode_Check(field));
    PyObject * encoded_field = PyUnicode_AsUTF8String(field);
    if (!encoded_field) {
      Py_DECREF(field);
      return false;
    }
    rosidl_runtime_c__String__assign(&ros_message->reason, PyBytes_AS_STRING(encoded_field));
    Py_DECREF(encoded_field);
    Py_DECREF(field);
  }
  {  // emergency_stop
    PyObject * field = PyObject_GetAttrString(_pymsg, "emergency_stop");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->emergency_stop = (Py_True == field);
    Py_DECREF(field);
  }
  {  // bumper_pressed
    PyObject * field = PyObject_GetAttrString(_pymsg, "bumper_pressed");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->bumper_pressed = (Py_True == field);
    Py_DECREF(field);
  }
  {  // localization_required
    PyObject * field = PyObject_GetAttrString(_pymsg, "localization_required");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->localization_required = (Py_True == field);
    Py_DECREF(field);
  }
  {  // scan_age_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "scan_age_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->scan_age_sec = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // odom_age_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "odom_age_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->odom_age_sec = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // battery_age_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "battery_age_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->battery_age_sec = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // localization_age_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "localization_age_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->localization_age_sec = PyFloat_AS_DOUBLE(field);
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
PyObject * warehouse_robot_interfaces__msg__safety_status__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of SafetyStatus */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("warehouse_robot_interfaces.msg._safety_status");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "SafetyStatus");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  warehouse_robot_interfaces__msg__SafetyStatus * ros_message = (warehouse_robot_interfaces__msg__SafetyStatus *)raw_ros_message;
  {  // command_allowed
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->command_allowed ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "command_allowed", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // latched
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->latched ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "latched", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // reason
    PyObject * field = NULL;
    field = PyUnicode_DecodeUTF8(
      ros_message->reason.data,
      strlen(ros_message->reason.data),
      "replace");
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "reason", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // emergency_stop
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->emergency_stop ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "emergency_stop", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // bumper_pressed
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->bumper_pressed ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "bumper_pressed", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // localization_required
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->localization_required ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "localization_required", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // scan_age_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->scan_age_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "scan_age_sec", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // odom_age_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->odom_age_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "odom_age_sec", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // battery_age_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->battery_age_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "battery_age_sec", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // localization_age_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->localization_age_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "localization_age_sec", field);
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
