# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/SystemMetrics.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_SystemMetrics(type):
    """Metaclass of message 'SystemMetrics'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('warehouse_robot_interfaces')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'warehouse_robot_interfaces.msg.SystemMetrics')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__system_metrics
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__system_metrics
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__system_metrics
            cls._TYPE_SUPPORT = module.type_support_msg__msg__system_metrics
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__system_metrics

            from builtin_interfaces.msg import Time
            if Time.__class__._TYPE_SUPPORT is None:
                Time.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class SystemMetrics(metaclass=Metaclass_SystemMetrics):
    """Message class 'SystemMetrics'."""

    __slots__ = [
        '_node_name',
        '_process_cpu_sec',
        '_resident_memory_mib',
        '_publish_frequency_hz',
        '_stamp',
    ]

    _fields_and_field_types = {
        'node_name': 'string',
        'process_cpu_sec': 'double',
        'resident_memory_mib': 'double',
        'publish_frequency_hz': 'double',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.node_name = kwargs.get('node_name', str())
        self.process_cpu_sec = kwargs.get('process_cpu_sec', float())
        self.resident_memory_mib = kwargs.get('resident_memory_mib', float())
        self.publish_frequency_hz = kwargs.get('publish_frequency_hz', float())
        from builtin_interfaces.msg import Time
        self.stamp = kwargs.get('stamp', Time())

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.__slots__, self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s[1:] + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.node_name != other.node_name:
            return False
        if self.process_cpu_sec != other.process_cpu_sec:
            return False
        if self.resident_memory_mib != other.resident_memory_mib:
            return False
        if self.publish_frequency_hz != other.publish_frequency_hz:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def node_name(self):
        """Message field 'node_name'."""
        return self._node_name

    @node_name.setter
    def node_name(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'node_name' field must be of type 'str'"
        self._node_name = value

    @builtins.property
    def process_cpu_sec(self):
        """Message field 'process_cpu_sec'."""
        return self._process_cpu_sec

    @process_cpu_sec.setter
    def process_cpu_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'process_cpu_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'process_cpu_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._process_cpu_sec = value

    @builtins.property
    def resident_memory_mib(self):
        """Message field 'resident_memory_mib'."""
        return self._resident_memory_mib

    @resident_memory_mib.setter
    def resident_memory_mib(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'resident_memory_mib' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'resident_memory_mib' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._resident_memory_mib = value

    @builtins.property
    def publish_frequency_hz(self):
        """Message field 'publish_frequency_hz'."""
        return self._publish_frequency_hz

    @publish_frequency_hz.setter
    def publish_frequency_hz(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'publish_frequency_hz' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'publish_frequency_hz' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._publish_frequency_hz = value

    @builtins.property
    def stamp(self):
        """Message field 'stamp'."""
        return self._stamp

    @stamp.setter
    def stamp(self, value):
        if __debug__:
            from builtin_interfaces.msg import Time
            assert \
                isinstance(value, Time), \
                "The 'stamp' field must be a sub message of type 'Time'"
        self._stamp = value
