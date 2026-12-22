# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/TransportFaultStatus.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_TransportFaultStatus(type):
    """Metaclass of message 'TransportFaultStatus'."""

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
                'warehouse_robot_interfaces.msg.TransportFaultStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__transport_fault_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__transport_fault_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__transport_fault_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__transport_fault_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__transport_fault_status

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


class TransportFaultStatus(metaclass=Metaclass_TransportFaultStatus):
    """Message class 'TransportFaultStatus'."""

    __slots__ = [
        '_target',
        '_fault_type',
        '_active',
        '_value',
        '_duration_sec',
        '_remaining_sec',
        '_seed',
        '_received_count',
        '_forwarded_count',
        '_dropped_count',
        '_duplicated_count',
        '_stamp',
    ]

    _fields_and_field_types = {
        'target': 'string',
        'fault_type': 'string',
        'active': 'boolean',
        'value': 'double',
        'duration_sec': 'double',
        'remaining_sec': 'double',
        'seed': 'uint64',
        'received_count': 'uint64',
        'forwarded_count': 'uint64',
        'dropped_count': 'uint64',
        'duplicated_count': 'uint64',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.target = kwargs.get('target', str())
        self.fault_type = kwargs.get('fault_type', str())
        self.active = kwargs.get('active', bool())
        self.value = kwargs.get('value', float())
        self.duration_sec = kwargs.get('duration_sec', float())
        self.remaining_sec = kwargs.get('remaining_sec', float())
        self.seed = kwargs.get('seed', int())
        self.received_count = kwargs.get('received_count', int())
        self.forwarded_count = kwargs.get('forwarded_count', int())
        self.dropped_count = kwargs.get('dropped_count', int())
        self.duplicated_count = kwargs.get('duplicated_count', int())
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
        if self.target != other.target:
            return False
        if self.fault_type != other.fault_type:
            return False
        if self.active != other.active:
            return False
        if self.value != other.value:
            return False
        if self.duration_sec != other.duration_sec:
            return False
        if self.remaining_sec != other.remaining_sec:
            return False
        if self.seed != other.seed:
            return False
        if self.received_count != other.received_count:
            return False
        if self.forwarded_count != other.forwarded_count:
            return False
        if self.dropped_count != other.dropped_count:
            return False
        if self.duplicated_count != other.duplicated_count:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def target(self):
        """Message field 'target'."""
        return self._target

    @target.setter
    def target(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'target' field must be of type 'str'"
        self._target = value

    @builtins.property
    def fault_type(self):
        """Message field 'fault_type'."""
        return self._fault_type

    @fault_type.setter
    def fault_type(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'fault_type' field must be of type 'str'"
        self._fault_type = value

    @builtins.property
    def active(self):
        """Message field 'active'."""
        return self._active

    @active.setter
    def active(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'active' field must be of type 'bool'"
        self._active = value

    @builtins.property
    def value(self):
        """Message field 'value'."""
        return self._value

    @value.setter
    def value(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'value' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'value' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._value = value

    @builtins.property
    def duration_sec(self):
        """Message field 'duration_sec'."""
        return self._duration_sec

    @duration_sec.setter
    def duration_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'duration_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'duration_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._duration_sec = value

    @builtins.property
    def remaining_sec(self):
        """Message field 'remaining_sec'."""
        return self._remaining_sec

    @remaining_sec.setter
    def remaining_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'remaining_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'remaining_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._remaining_sec = value

    @builtins.property
    def seed(self):
        """Message field 'seed'."""
        return self._seed

    @seed.setter
    def seed(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'seed' field must be of type 'int'"
            assert value >= 0 and value < 18446744073709551616, \
                "The 'seed' field must be an unsigned integer in [0, 18446744073709551615]"
        self._seed = value

    @builtins.property
    def received_count(self):
        """Message field 'received_count'."""
        return self._received_count

    @received_count.setter
    def received_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'received_count' field must be of type 'int'"
            assert value >= 0 and value < 18446744073709551616, \
                "The 'received_count' field must be an unsigned integer in [0, 18446744073709551615]"
        self._received_count = value

    @builtins.property
    def forwarded_count(self):
        """Message field 'forwarded_count'."""
        return self._forwarded_count

    @forwarded_count.setter
    def forwarded_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'forwarded_count' field must be of type 'int'"
            assert value >= 0 and value < 18446744073709551616, \
                "The 'forwarded_count' field must be an unsigned integer in [0, 18446744073709551615]"
        self._forwarded_count = value

    @builtins.property
    def dropped_count(self):
        """Message field 'dropped_count'."""
        return self._dropped_count

    @dropped_count.setter
    def dropped_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'dropped_count' field must be of type 'int'"
            assert value >= 0 and value < 18446744073709551616, \
                "The 'dropped_count' field must be an unsigned integer in [0, 18446744073709551615]"
        self._dropped_count = value

    @builtins.property
    def duplicated_count(self):
        """Message field 'duplicated_count'."""
        return self._duplicated_count

    @duplicated_count.setter
    def duplicated_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'duplicated_count' field must be of type 'int'"
            assert value >= 0 and value < 18446744073709551616, \
                "The 'duplicated_count' field must be an unsigned integer in [0, 18446744073709551615]"
        self._duplicated_count = value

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
