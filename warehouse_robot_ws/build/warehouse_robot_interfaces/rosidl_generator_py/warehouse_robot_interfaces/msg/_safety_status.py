# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/SafetyStatus.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_SafetyStatus(type):
    """Metaclass of message 'SafetyStatus'."""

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
                'warehouse_robot_interfaces.msg.SafetyStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__safety_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__safety_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__safety_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__safety_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__safety_status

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


class SafetyStatus(metaclass=Metaclass_SafetyStatus):
    """Message class 'SafetyStatus'."""

    __slots__ = [
        '_command_allowed',
        '_latched',
        '_reason',
        '_emergency_stop',
        '_bumper_pressed',
        '_localization_required',
        '_scan_age_sec',
        '_odom_age_sec',
        '_battery_age_sec',
        '_localization_age_sec',
        '_stamp',
    ]

    _fields_and_field_types = {
        'command_allowed': 'boolean',
        'latched': 'boolean',
        'reason': 'string',
        'emergency_stop': 'boolean',
        'bumper_pressed': 'boolean',
        'localization_required': 'boolean',
        'scan_age_sec': 'double',
        'odom_age_sec': 'double',
        'battery_age_sec': 'double',
        'localization_age_sec': 'double',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.command_allowed = kwargs.get('command_allowed', bool())
        self.latched = kwargs.get('latched', bool())
        self.reason = kwargs.get('reason', str())
        self.emergency_stop = kwargs.get('emergency_stop', bool())
        self.bumper_pressed = kwargs.get('bumper_pressed', bool())
        self.localization_required = kwargs.get('localization_required', bool())
        self.scan_age_sec = kwargs.get('scan_age_sec', float())
        self.odom_age_sec = kwargs.get('odom_age_sec', float())
        self.battery_age_sec = kwargs.get('battery_age_sec', float())
        self.localization_age_sec = kwargs.get('localization_age_sec', float())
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
        if self.command_allowed != other.command_allowed:
            return False
        if self.latched != other.latched:
            return False
        if self.reason != other.reason:
            return False
        if self.emergency_stop != other.emergency_stop:
            return False
        if self.bumper_pressed != other.bumper_pressed:
            return False
        if self.localization_required != other.localization_required:
            return False
        if self.scan_age_sec != other.scan_age_sec:
            return False
        if self.odom_age_sec != other.odom_age_sec:
            return False
        if self.battery_age_sec != other.battery_age_sec:
            return False
        if self.localization_age_sec != other.localization_age_sec:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def command_allowed(self):
        """Message field 'command_allowed'."""
        return self._command_allowed

    @command_allowed.setter
    def command_allowed(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'command_allowed' field must be of type 'bool'"
        self._command_allowed = value

    @builtins.property
    def latched(self):
        """Message field 'latched'."""
        return self._latched

    @latched.setter
    def latched(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'latched' field must be of type 'bool'"
        self._latched = value

    @builtins.property
    def reason(self):
        """Message field 'reason'."""
        return self._reason

    @reason.setter
    def reason(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'reason' field must be of type 'str'"
        self._reason = value

    @builtins.property
    def emergency_stop(self):
        """Message field 'emergency_stop'."""
        return self._emergency_stop

    @emergency_stop.setter
    def emergency_stop(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'emergency_stop' field must be of type 'bool'"
        self._emergency_stop = value

    @builtins.property
    def bumper_pressed(self):
        """Message field 'bumper_pressed'."""
        return self._bumper_pressed

    @bumper_pressed.setter
    def bumper_pressed(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'bumper_pressed' field must be of type 'bool'"
        self._bumper_pressed = value

    @builtins.property
    def localization_required(self):
        """Message field 'localization_required'."""
        return self._localization_required

    @localization_required.setter
    def localization_required(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'localization_required' field must be of type 'bool'"
        self._localization_required = value

    @builtins.property
    def scan_age_sec(self):
        """Message field 'scan_age_sec'."""
        return self._scan_age_sec

    @scan_age_sec.setter
    def scan_age_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'scan_age_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'scan_age_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._scan_age_sec = value

    @builtins.property
    def odom_age_sec(self):
        """Message field 'odom_age_sec'."""
        return self._odom_age_sec

    @odom_age_sec.setter
    def odom_age_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'odom_age_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'odom_age_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._odom_age_sec = value

    @builtins.property
    def battery_age_sec(self):
        """Message field 'battery_age_sec'."""
        return self._battery_age_sec

    @battery_age_sec.setter
    def battery_age_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'battery_age_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'battery_age_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._battery_age_sec = value

    @builtins.property
    def localization_age_sec(self):
        """Message field 'localization_age_sec'."""
        return self._localization_age_sec

    @localization_age_sec.setter
    def localization_age_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'localization_age_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'localization_age_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._localization_age_sec = value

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
