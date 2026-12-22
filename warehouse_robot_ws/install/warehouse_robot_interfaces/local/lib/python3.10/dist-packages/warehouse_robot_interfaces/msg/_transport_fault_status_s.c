// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from warehouse_robot_interfaces:msg/TransportFaultStatus.idl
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
#include "warehouse_robot_interfaces/msg/detail/transport_fault_status__struct.h"
#include "warehouse_robot_interfaces/msg/detail/transport_fault_status__functions.h"

#include "rosidl_runtime_c/string.h"
#include "rosidl_runtime_c/string_functions.h"

ROSIDL_GENERATOR_C_IMPORT
bool builtin_interfaces__msg__time__convert_from_py(PyObject * _pymsg, void * _ros_message);
ROSIDL_GENERATOR_C_IMPORT
PyObject * builtin_interfaces__msg__time__convert_to_py(void * raw_ros_message);

ROSIDL_GENERATOR_C_EXPORT
bool warehouse_robot_interfaces__msg__transport_fault_status__convert_from_py(PyObject * _pymsg, void * _ros_message)
{
  // check that the passed message is of the expected Python class
  {
    char full_classname_dest[76];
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
    assert(strncmp("warehouse_robot_interfaces.msg._transport_fault_status.TransportFaultStatus", full_classname_dest, 75) == 0);
  }
  warehouse_robot_interfaces__msg__TransportFaultStatus * ros_message = _ros_message;
  {  // target
    PyObject * field = PyObject_GetAttrString(_pymsg, "target");
    if (!field) {
      return false;
    }
    assert(PyUnicode_Check(field));
    PyObject * encoded_field = PyUnicode_AsUTF8String(field);
    if (!encoded_field) {
      Py_DECREF(field);
      return false;
    }
    rosidl_runtime_c__String__assign(&ros_message->target, PyBytes_AS_STRING(encoded_field));
    Py_DECREF(encoded_field);
    Py_DECREF(field);
  }
  {  // fault_type
    PyObject * field = PyObject_GetAttrString(_pymsg, "fault_type");
    if (!field) {
      return false;
    }
    assert(PyUnicode_Check(field));
    PyObject * encoded_field = PyUnicode_AsUTF8String(field);
    if (!encoded_field) {
      Py_DECREF(field);
      return false;
    }
    rosidl_runtime_c__String__assign(&ros_message->fault_type, PyBytes_AS_STRING(encoded_field));
    Py_DECREF(encoded_field);
    Py_DECREF(field);
  }
  {  // active
    PyObject * field = PyObject_GetAttrString(_pymsg, "active");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->active = (Py_True == field);
    Py_DECREF(field);
  }
  {  // value
    PyObject * field = PyObject_GetAttrString(_pymsg, "value");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->value = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // duration_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "duration_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->duration_sec = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // remaining_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "remaining_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->remaining_sec = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // seed
    PyObject * field = PyObject_GetAttrString(_pymsg, "seed");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->seed = PyLong_AsUnsignedLongLong(field);
    Py_DECREF(field);
  }
  {  // received_count
    PyObject * field = PyObject_GetAttrString(_pymsg, "received_count");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->received_count = PyLong_AsUnsignedLongLong(field);
    Py_DECREF(field);
  }
  {  // forwarded_count
    PyObject * field = PyObject_GetAttrString(_pymsg, "forwarded_count");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->forwarded_count = PyLong_AsUnsignedLongLong(field);
    Py_DECREF(field);
  }
  {  // dropped_count
    PyObject * field = PyObject_GetAttrString(_pymsg, "dropped_count");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->dropped_count = PyLong_AsUnsignedLongLong(field);
    Py_DECREF(field);
  }
  {  // duplicated_count
    PyObject * field = PyObject_GetAttrString(_pymsg, "duplicated_count");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->duplicated_count = PyLong_AsUnsignedLongLong(field);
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
PyObject * warehouse_robot_interfaces__msg__transport_fault_status__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of TransportFaultStatus */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("warehouse_robot_interfaces.msg._transport_fault_status");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "TransportFaultStatus");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  warehouse_robot_interfaces__msg__TransportFaultStatus * ros_message = (warehouse_robot_interfaces__msg__TransportFaultStatus *)raw_ros_message;
  {  // target
    PyObject * field = NULL;
    field = PyUnicode_DecodeUTF8(
      ros_message->target.data,
      strlen(ros_message->target.data),
      "replace");
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "target", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // fault_type
    PyObject * field = NULL;
    field = PyUnicode_DecodeUTF8(
      ros_message->fault_type.data,
      strlen(ros_message->fault_type.data),
      "replace");
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "fault_type", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // active
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->active ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "active", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // value
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->value);
    {
      int rc = PyObject_SetAttrString(_pymessage, "value", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // duration_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->duration_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "duration_sec", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // remaining_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->remaining_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "remaining_sec", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // seed
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLongLong(ros_message->seed);
    {
      int rc = PyObject_SetAttrString(_pymessage, "seed", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // received_count
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLongLong(ros_message->received_count);
    {
      int rc = PyObject_SetAttrString(_pymessage, "received_count", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // forwarded_count
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLongLong(ros_message->forwarded_count);
    {
      int rc = PyObject_SetAttrString(_pymessage, "forwarded_count", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // dropped_count
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLongLong(ros_message->dropped_count);
    {
      int rc = PyObject_SetAttrString(_pymessage, "dropped_count", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // duplicated_count
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLongLong(ros_message->duplicated_count);
    {
      int rc = PyObject_SetAttrString(_pymessage, "duplicated_count", field);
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
