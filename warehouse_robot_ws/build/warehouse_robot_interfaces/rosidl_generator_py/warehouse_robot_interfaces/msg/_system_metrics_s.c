// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from warehouse_robot_interfaces:msg/SystemMetrics.idl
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
#include "warehouse_robot_interfaces/msg/detail/system_metrics__struct.h"
#include "warehouse_robot_interfaces/msg/detail/system_metrics__functions.h"

#include "rosidl_runtime_c/string.h"
#include "rosidl_runtime_c/string_functions.h"

ROSIDL_GENERATOR_C_IMPORT
bool builtin_interfaces__msg__time__convert_from_py(PyObject * _pymsg, void * _ros_message);
ROSIDL_GENERATOR_C_IMPORT
PyObject * builtin_interfaces__msg__time__convert_to_py(void * raw_ros_message);

ROSIDL_GENERATOR_C_EXPORT
bool warehouse_robot_interfaces__msg__system_metrics__convert_from_py(PyObject * _pymsg, void * _ros_message)
{
  // check that the passed message is of the expected Python class
  {
    char full_classname_dest[61];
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
    assert(strncmp("warehouse_robot_interfaces.msg._system_metrics.SystemMetrics", full_classname_dest, 60) == 0);
  }
  warehouse_robot_interfaces__msg__SystemMetrics * ros_message = _ros_message;
  {  // node_name
    PyObject * field = PyObject_GetAttrString(_pymsg, "node_name");
    if (!field) {
      return false;
    }
    assert(PyUnicode_Check(field));
    PyObject * encoded_field = PyUnicode_AsUTF8String(field);
    if (!encoded_field) {
      Py_DECREF(field);
      return false;
    }
    rosidl_runtime_c__String__assign(&ros_message->node_name, PyBytes_AS_STRING(encoded_field));
    Py_DECREF(encoded_field);
    Py_DECREF(field);
  }
  {  // process_cpu_sec
    PyObject * field = PyObject_GetAttrString(_pymsg, "process_cpu_sec");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->process_cpu_sec = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // resident_memory_mib
    PyObject * field = PyObject_GetAttrString(_pymsg, "resident_memory_mib");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->resident_memory_mib = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // publish_frequency_hz
    PyObject * field = PyObject_GetAttrString(_pymsg, "publish_frequency_hz");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->publish_frequency_hz = PyFloat_AS_DOUBLE(field);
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
PyObject * warehouse_robot_interfaces__msg__system_metrics__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of SystemMetrics */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("warehouse_robot_interfaces.msg._system_metrics");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "SystemMetrics");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  warehouse_robot_interfaces__msg__SystemMetrics * ros_message = (warehouse_robot_interfaces__msg__SystemMetrics *)raw_ros_message;
  {  // node_name
    PyObject * field = NULL;
    field = PyUnicode_DecodeUTF8(
      ros_message->node_name.data,
      strlen(ros_message->node_name.data),
      "replace");
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "node_name", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // process_cpu_sec
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->process_cpu_sec);
    {
      int rc = PyObject_SetAttrString(_pymessage, "process_cpu_sec", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // resident_memory_mib
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->resident_memory_mib);
    {
      int rc = PyObject_SetAttrString(_pymessage, "resident_memory_mib", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // publish_frequency_hz
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->publish_frequency_hz);
    {
      int rc = PyObject_SetAttrString(_pymessage, "publish_frequency_hz", field);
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
