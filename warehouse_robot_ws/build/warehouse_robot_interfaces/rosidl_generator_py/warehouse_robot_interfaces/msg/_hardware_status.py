# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/HardwareStatus.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_HardwareStatus(type):
    """Metaclass of message 'HardwareStatus'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'MODE_UNKNOWN': 0,
        'MODE_SIL': 1,
        'MODE_GAZEBO': 2,
        'MODE_HARDWARE': 3,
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
                'warehouse_robot_interfaces.msg.HardwareStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__hardware_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__hardware_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__hardware_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__hardware_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__hardware_status

            from builtin_interfaces.msg import Time
            if Time.__class__._TYPE_SUPPORT is None:
                Time.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
            'MODE_UNKNOWN': cls.__constants['MODE_UNKNOWN'],
            'MODE_SIL': cls.__constants['MODE_SIL'],
            'MODE_GAZEBO': cls.__constants['MODE_GAZEBO'],
            'MODE_HARDWARE': cls.__constants['MODE_HARDWARE'],
        }

    @property
    def MODE_UNKNOWN(self):
        """Message constant 'MODE_UNKNOWN'."""
        return Metaclass_HardwareStatus.__constants['MODE_UNKNOWN']

    @property
    def MODE_SIL(self):
        """Message constant 'MODE_SIL'."""
        return Metaclass_HardwareStatus.__constants['MODE_SIL']

    @property
    def MODE_GAZEBO(self):
        """Message constant 'MODE_GAZEBO'."""
        return Metaclass_HardwareStatus.__constants['MODE_GAZEBO']

    @property
    def MODE_HARDWARE(self):
        """Message constant 'MODE_HARDWARE'."""
        return Metaclass_HardwareStatus.__constants['MODE_HARDWARE']


class HardwareStatus(metaclass=Metaclass_HardwareStatus):
    """
    Message class 'HardwareStatus'.

    Constants:
      MODE_UNKNOWN
      MODE_SIL
      MODE_GAZEBO
      MODE_HARDWARE
    """

    __slots__ = [
        '_mode',
        '_mode_label',
        '_profile_name',
        '_ready',
        '_capabilities',
        '_missing_requirements',
        '_error_code',
        '_error_message',
        '_stamp',
    ]

    _fields_and_field_types = {
        'mode': 'uint8',
        'mode_label': 'string',
        'profile_name': 'string',
        'ready': 'boolean',
        'capabilities': 'sequence<string>',
        'missing_requirements': 'sequence<string>',
        'error_code': 'string',
        'error_message': 'string',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.UnboundedString()),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.UnboundedString()),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.mode = kwargs.get('mode', int())
        self.mode_label = kwargs.get('mode_label', str())
        self.profile_name = kwargs.get('profile_name', str())
        self.ready = kwargs.get('ready', bool())
        self.capabilities = kwargs.get('capabilities', [])
        self.missing_requirements = kwargs.get('missing_requirements', [])
        self.error_code = kwargs.get('error_code', str())
        self.error_message = kwargs.get('error_message', str())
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
        if self.mode != other.mode:
            return False
        if self.mode_label != other.mode_label:
            return False
        if self.profile_name != other.profile_name:
            return False
        if self.ready != other.ready:
            return False
        if self.capabilities != other.capabilities:
            return False
        if self.missing_requirements != other.missing_requirements:
            return False
        if self.error_code != other.error_code:
            return False
        if self.error_message != other.error_message:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def mode(self):
        """Message field 'mode'."""
        return self._mode

    @mode.setter
    def mode(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'mode' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'mode' field must be an unsigned integer in [0, 255]"
        self._mode = value

    @builtins.property
    def mode_label(self):
        """Message field 'mode_label'."""
        return self._mode_label

    @mode_label.setter
    def mode_label(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'mode_label' field must be of type 'str'"
        self._mode_label = value

    @builtins.property
    def profile_name(self):
        """Message field 'profile_name'."""
        return self._profile_name

    @profile_name.setter
    def profile_name(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'profile_name' field must be of type 'str'"
        self._profile_name = value

    @builtins.property
    def ready(self):
        """Message field 'ready'."""
        return self._ready

    @ready.setter
    def ready(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'ready' field must be of type 'bool'"
        self._ready = value

    @builtins.property
    def capabilities(self):
        """Message field 'capabilities'."""
        return self._capabilities

    @capabilities.setter
    def capabilities(self, value):
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, str) for v in value) and
                 True), \
                "The 'capabilities' field must be a set or sequence and each value of type 'str'"
        self._capabilities = value

    @builtins.property
    def missing_requirements(self):
        """Message field 'missing_requirements'."""
        return self._missing_requirements

    @missing_requirements.setter
    def missing_requirements(self, value):
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, str) for v in value) and
                 True), \
                "The 'missing_requirements' field must be a set or sequence and each value of type 'str'"
        self._missing_requirements = value

    @builtins.property
    def error_code(self):
        """Message field 'error_code'."""
        return self._error_code

    @error_code.setter
    def error_code(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'error_code' field must be of type 'str'"
        self._error_code = value

    @builtins.property
    def error_message(self):
        """Message field 'error_message'."""
        return self._error_message

    @error_message.setter
    def error_message(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'error_message' field must be of type 'str'"
        self._error_message = value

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
