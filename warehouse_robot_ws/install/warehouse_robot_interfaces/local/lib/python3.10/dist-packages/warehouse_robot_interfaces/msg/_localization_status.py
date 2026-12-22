# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/LocalizationStatus.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_LocalizationStatus(type):
    """Metaclass of message 'LocalizationStatus'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'STATE_UNINITIALIZED': 0,
        'STATE_INITIALIZING': 1,
        'STATE_LOCALIZED': 2,
        'STATE_STALE': 3,
        'STATE_UNCERTAIN': 4,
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
                'warehouse_robot_interfaces.msg.LocalizationStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__localization_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__localization_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__localization_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__localization_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__localization_status

            from builtin_interfaces.msg import Time
            if Time.__class__._TYPE_SUPPORT is None:
                Time.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
            'STATE_UNINITIALIZED': cls.__constants['STATE_UNINITIALIZED'],
            'STATE_INITIALIZING': cls.__constants['STATE_INITIALIZING'],
            'STATE_LOCALIZED': cls.__constants['STATE_LOCALIZED'],
            'STATE_STALE': cls.__constants['STATE_STALE'],
            'STATE_UNCERTAIN': cls.__constants['STATE_UNCERTAIN'],
        }

    @property
    def STATE_UNINITIALIZED(self):
        """Message constant 'STATE_UNINITIALIZED'."""
        return Metaclass_LocalizationStatus.__constants['STATE_UNINITIALIZED']

    @property
    def STATE_INITIALIZING(self):
        """Message constant 'STATE_INITIALIZING'."""
        return Metaclass_LocalizationStatus.__constants['STATE_INITIALIZING']

    @property
    def STATE_LOCALIZED(self):
        """Message constant 'STATE_LOCALIZED'."""
        return Metaclass_LocalizationStatus.__constants['STATE_LOCALIZED']

    @property
    def STATE_STALE(self):
        """Message constant 'STATE_STALE'."""
        return Metaclass_LocalizationStatus.__constants['STATE_STALE']

    @property
    def STATE_UNCERTAIN(self):
        """Message constant 'STATE_UNCERTAIN'."""
        return Metaclass_LocalizationStatus.__constants['STATE_UNCERTAIN']


class LocalizationStatus(metaclass=Metaclass_LocalizationStatus):
    """
    Message class 'LocalizationStatus'.

    Constants:
      STATE_UNINITIALIZED
      STATE_INITIALIZING
      STATE_LOCALIZED
      STATE_STALE
      STATE_UNCERTAIN
    """

    __slots__ = [
        '_localized',
        '_state',
        '_state_label',
        '_position_variance',
        '_yaw_variance',
        '_data_age_sec',
        '_map_id',
        '_map_checksum',
        '_stamp',
    ]

    _fields_and_field_types = {
        'localized': 'boolean',
        'state': 'uint8',
        'state_label': 'string',
        'position_variance': 'double',
        'yaw_variance': 'double',
        'data_age_sec': 'double',
        'map_id': 'string',
        'map_checksum': 'string',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.localized = kwargs.get('localized', bool())
        self.state = kwargs.get('state', int())
        self.state_label = kwargs.get('state_label', str())
        self.position_variance = kwargs.get('position_variance', float())
        self.yaw_variance = kwargs.get('yaw_variance', float())
        self.data_age_sec = kwargs.get('data_age_sec', float())
        self.map_id = kwargs.get('map_id', str())
        self.map_checksum = kwargs.get('map_checksum', str())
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
        if self.localized != other.localized:
            return False
        if self.state != other.state:
            return False
        if self.state_label != other.state_label:
            return False
        if self.position_variance != other.position_variance:
            return False
        if self.yaw_variance != other.yaw_variance:
            return False
        if self.data_age_sec != other.data_age_sec:
            return False
        if self.map_id != other.map_id:
            return False
        if self.map_checksum != other.map_checksum:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def localized(self):
        """Message field 'localized'."""
        return self._localized

    @localized.setter
    def localized(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'localized' field must be of type 'bool'"
        self._localized = value

    @builtins.property
    def state(self):
        """Message field 'state'."""
        return self._state

    @state.setter
    def state(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'state' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'state' field must be an unsigned integer in [0, 255]"
        self._state = value

    @builtins.property
    def state_label(self):
        """Message field 'state_label'."""
        return self._state_label

    @state_label.setter
    def state_label(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'state_label' field must be of type 'str'"
        self._state_label = value

    @builtins.property
    def position_variance(self):
        """Message field 'position_variance'."""
        return self._position_variance

    @position_variance.setter
    def position_variance(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'position_variance' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'position_variance' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._position_variance = value

    @builtins.property
    def yaw_variance(self):
        """Message field 'yaw_variance'."""
        return self._yaw_variance

    @yaw_variance.setter
    def yaw_variance(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'yaw_variance' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'yaw_variance' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._yaw_variance = value

    @builtins.property
    def data_age_sec(self):
        """Message field 'data_age_sec'."""
        return self._data_age_sec

    @data_age_sec.setter
    def data_age_sec(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'data_age_sec' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'data_age_sec' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._data_age_sec = value

    @builtins.property
    def map_id(self):
        """Message field 'map_id'."""
        return self._map_id

    @map_id.setter
    def map_id(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'map_id' field must be of type 'str'"
        self._map_id = value

    @builtins.property
    def map_checksum(self):
        """Message field 'map_checksum'."""
        return self._map_checksum

    @map_checksum.setter
    def map_checksum(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'map_checksum' field must be of type 'str'"
        self._map_checksum = value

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
