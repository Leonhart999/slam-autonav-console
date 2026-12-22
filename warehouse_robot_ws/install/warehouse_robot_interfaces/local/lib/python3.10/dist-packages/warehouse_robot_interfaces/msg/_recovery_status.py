# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/RecoveryStatus.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_RecoveryStatus(type):
    """Metaclass of message 'RecoveryStatus'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'STATE_IDLE': 0,
        'STATE_RUNNING': 1,
        'STATE_SUCCEEDED': 2,
        'STATE_FAILED': 3,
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
                'warehouse_robot_interfaces.msg.RecoveryStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__recovery_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__recovery_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__recovery_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__recovery_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__recovery_status

            from builtin_interfaces.msg import Time
            if Time.__class__._TYPE_SUPPORT is None:
                Time.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
            'STATE_IDLE': cls.__constants['STATE_IDLE'],
            'STATE_RUNNING': cls.__constants['STATE_RUNNING'],
            'STATE_SUCCEEDED': cls.__constants['STATE_SUCCEEDED'],
            'STATE_FAILED': cls.__constants['STATE_FAILED'],
        }

    @property
    def STATE_IDLE(self):
        """Message constant 'STATE_IDLE'."""
        return Metaclass_RecoveryStatus.__constants['STATE_IDLE']

    @property
    def STATE_RUNNING(self):
        """Message constant 'STATE_RUNNING'."""
        return Metaclass_RecoveryStatus.__constants['STATE_RUNNING']

    @property
    def STATE_SUCCEEDED(self):
        """Message constant 'STATE_SUCCEEDED'."""
        return Metaclass_RecoveryStatus.__constants['STATE_SUCCEEDED']

    @property
    def STATE_FAILED(self):
        """Message constant 'STATE_FAILED'."""
        return Metaclass_RecoveryStatus.__constants['STATE_FAILED']


class RecoveryStatus(metaclass=Metaclass_RecoveryStatus):
    """
    Message class 'RecoveryStatus'.

    Constants:
      STATE_IDLE
      STATE_RUNNING
      STATE_SUCCEEDED
      STATE_FAILED
    """

    __slots__ = [
        '_state',
        '_state_label',
        '_mission_id',
        '_stage',
        '_strategy',
        '_attempt',
        '_maximum_attempts',
        '_trigger_error_code',
        '_reason',
        '_stamp',
    ]

    _fields_and_field_types = {
        'state': 'uint8',
        'state_label': 'string',
        'mission_id': 'string',
        'stage': 'string',
        'strategy': 'string',
        'attempt': 'uint32',
        'maximum_attempts': 'uint32',
        'trigger_error_code': 'uint16',
        'reason': 'string',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint16'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.state = kwargs.get('state', int())
        self.state_label = kwargs.get('state_label', str())
        self.mission_id = kwargs.get('mission_id', str())
        self.stage = kwargs.get('stage', str())
        self.strategy = kwargs.get('strategy', str())
        self.attempt = kwargs.get('attempt', int())
        self.maximum_attempts = kwargs.get('maximum_attempts', int())
        self.trigger_error_code = kwargs.get('trigger_error_code', int())
        self.reason = kwargs.get('reason', str())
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
        if self.state != other.state:
            return False
        if self.state_label != other.state_label:
            return False
        if self.mission_id != other.mission_id:
            return False
        if self.stage != other.stage:
            return False
        if self.strategy != other.strategy:
            return False
        if self.attempt != other.attempt:
            return False
        if self.maximum_attempts != other.maximum_attempts:
            return False
        if self.trigger_error_code != other.trigger_error_code:
            return False
        if self.reason != other.reason:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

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
    def mission_id(self):
        """Message field 'mission_id'."""
        return self._mission_id

    @mission_id.setter
    def mission_id(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'mission_id' field must be of type 'str'"
        self._mission_id = value

    @builtins.property
    def stage(self):
        """Message field 'stage'."""
        return self._stage

    @stage.setter
    def stage(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'stage' field must be of type 'str'"
        self._stage = value

    @builtins.property
    def strategy(self):
        """Message field 'strategy'."""
        return self._strategy

    @strategy.setter
    def strategy(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'strategy' field must be of type 'str'"
        self._strategy = value

    @builtins.property
    def attempt(self):
        """Message field 'attempt'."""
        return self._attempt

    @attempt.setter
    def attempt(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'attempt' field must be of type 'int'"
            assert value >= 0 and value < 4294967296, \
                "The 'attempt' field must be an unsigned integer in [0, 4294967295]"
        self._attempt = value

    @builtins.property
    def maximum_attempts(self):
        """Message field 'maximum_attempts'."""
        return self._maximum_attempts

    @maximum_attempts.setter
    def maximum_attempts(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'maximum_attempts' field must be of type 'int'"
            assert value >= 0 and value < 4294967296, \
                "The 'maximum_attempts' field must be an unsigned integer in [0, 4294967295]"
        self._maximum_attempts = value

    @builtins.property
    def trigger_error_code(self):
        """Message field 'trigger_error_code'."""
        return self._trigger_error_code

    @trigger_error_code.setter
    def trigger_error_code(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'trigger_error_code' field must be of type 'int'"
            assert value >= 0 and value < 65536, \
                "The 'trigger_error_code' field must be an unsigned integer in [0, 65535]"
        self._trigger_error_code = value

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
