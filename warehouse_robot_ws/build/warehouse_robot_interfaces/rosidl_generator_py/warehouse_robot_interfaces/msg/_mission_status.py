# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/MissionStatus.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_MissionStatus(type):
    """Metaclass of message 'MissionStatus'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'STATE_IDLE': 0,
        'STATE_RUNNING': 1,
        'STATE_PAUSED': 2,
        'STATE_COMPLETED': 3,
        'STATE_CANCELED': 4,
        'STATE_FAILED': 5,
        'STATE_REJECTED': 6,
        'ERROR_NONE': 0,
        'ERROR_BUSY': 100,
        'ERROR_ODOMETRY_UNAVAILABLE': 101,
        'ERROR_MAP_UNAVAILABLE': 102,
        'ERROR_LOCALIZATION_UNAVAILABLE': 103,
        'ERROR_LOW_BATTERY': 104,
        'ERROR_TARGET_INVALID': 105,
        'ERROR_HARDWARE_UNAVAILABLE': 106,
        'ERROR_NAV2_UNAVAILABLE': 200,
        'ERROR_NAV2_REJECTED': 201,
        'ERROR_NAV2_FAILED': 202,
        'ERROR_NAVIGATION_TIMEOUT': 203,
        'ERROR_CRITICAL_BATTERY': 204,
        'ERROR_SAFETY_STOP': 205,
        'ERROR_NAVIGATION_STALLED': 206,
        'ERROR_CANCELED': 300,
        'ERROR_CONTROL_REJECTED': 301,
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
                'warehouse_robot_interfaces.msg.MissionStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__mission_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__mission_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__mission_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__mission_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__mission_status

            from builtin_interfaces.msg import Time
            if Time.__class__._TYPE_SUPPORT is None:
                Time.__class__.__import_type_support__()

            from geometry_msgs.msg import Pose2D
            if Pose2D.__class__._TYPE_SUPPORT is None:
                Pose2D.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
            'STATE_IDLE': cls.__constants['STATE_IDLE'],
            'STATE_RUNNING': cls.__constants['STATE_RUNNING'],
            'STATE_PAUSED': cls.__constants['STATE_PAUSED'],
            'STATE_COMPLETED': cls.__constants['STATE_COMPLETED'],
            'STATE_CANCELED': cls.__constants['STATE_CANCELED'],
            'STATE_FAILED': cls.__constants['STATE_FAILED'],
            'STATE_REJECTED': cls.__constants['STATE_REJECTED'],
            'ERROR_NONE': cls.__constants['ERROR_NONE'],
            'ERROR_BUSY': cls.__constants['ERROR_BUSY'],
            'ERROR_ODOMETRY_UNAVAILABLE': cls.__constants['ERROR_ODOMETRY_UNAVAILABLE'],
            'ERROR_MAP_UNAVAILABLE': cls.__constants['ERROR_MAP_UNAVAILABLE'],
            'ERROR_LOCALIZATION_UNAVAILABLE': cls.__constants['ERROR_LOCALIZATION_UNAVAILABLE'],
            'ERROR_LOW_BATTERY': cls.__constants['ERROR_LOW_BATTERY'],
            'ERROR_TARGET_INVALID': cls.__constants['ERROR_TARGET_INVALID'],
            'ERROR_HARDWARE_UNAVAILABLE': cls.__constants['ERROR_HARDWARE_UNAVAILABLE'],
            'ERROR_NAV2_UNAVAILABLE': cls.__constants['ERROR_NAV2_UNAVAILABLE'],
            'ERROR_NAV2_REJECTED': cls.__constants['ERROR_NAV2_REJECTED'],
            'ERROR_NAV2_FAILED': cls.__constants['ERROR_NAV2_FAILED'],
            'ERROR_NAVIGATION_TIMEOUT': cls.__constants['ERROR_NAVIGATION_TIMEOUT'],
            'ERROR_CRITICAL_BATTERY': cls.__constants['ERROR_CRITICAL_BATTERY'],
            'ERROR_SAFETY_STOP': cls.__constants['ERROR_SAFETY_STOP'],
            'ERROR_NAVIGATION_STALLED': cls.__constants['ERROR_NAVIGATION_STALLED'],
            'ERROR_CANCELED': cls.__constants['ERROR_CANCELED'],
            'ERROR_CONTROL_REJECTED': cls.__constants['ERROR_CONTROL_REJECTED'],
        }

    @property
    def STATE_IDLE(self):
        """Message constant 'STATE_IDLE'."""
        return Metaclass_MissionStatus.__constants['STATE_IDLE']

    @property
    def STATE_RUNNING(self):
        """Message constant 'STATE_RUNNING'."""
        return Metaclass_MissionStatus.__constants['STATE_RUNNING']

    @property
    def STATE_PAUSED(self):
        """Message constant 'STATE_PAUSED'."""
        return Metaclass_MissionStatus.__constants['STATE_PAUSED']

    @property
    def STATE_COMPLETED(self):
        """Message constant 'STATE_COMPLETED'."""
        return Metaclass_MissionStatus.__constants['STATE_COMPLETED']

    @property
    def STATE_CANCELED(self):
        """Message constant 'STATE_CANCELED'."""
        return Metaclass_MissionStatus.__constants['STATE_CANCELED']

    @property
    def STATE_FAILED(self):
        """Message constant 'STATE_FAILED'."""
        return Metaclass_MissionStatus.__constants['STATE_FAILED']

    @property
    def STATE_REJECTED(self):
        """Message constant 'STATE_REJECTED'."""
        return Metaclass_MissionStatus.__constants['STATE_REJECTED']

    @property
    def ERROR_NONE(self):
        """Message constant 'ERROR_NONE'."""
        return Metaclass_MissionStatus.__constants['ERROR_NONE']

    @property
    def ERROR_BUSY(self):
        """Message constant 'ERROR_BUSY'."""
        return Metaclass_MissionStatus.__constants['ERROR_BUSY']

    @property
    def ERROR_ODOMETRY_UNAVAILABLE(self):
        """Message constant 'ERROR_ODOMETRY_UNAVAILABLE'."""
        return Metaclass_MissionStatus.__constants['ERROR_ODOMETRY_UNAVAILABLE']

    @property
    def ERROR_MAP_UNAVAILABLE(self):
        """Message constant 'ERROR_MAP_UNAVAILABLE'."""
        return Metaclass_MissionStatus.__constants['ERROR_MAP_UNAVAILABLE']

    @property
    def ERROR_LOCALIZATION_UNAVAILABLE(self):
        """Message constant 'ERROR_LOCALIZATION_UNAVAILABLE'."""
        return Metaclass_MissionStatus.__constants['ERROR_LOCALIZATION_UNAVAILABLE']

    @property
    def ERROR_LOW_BATTERY(self):
        """Message constant 'ERROR_LOW_BATTERY'."""
        return Metaclass_MissionStatus.__constants['ERROR_LOW_BATTERY']

    @property
    def ERROR_TARGET_INVALID(self):
        """Message constant 'ERROR_TARGET_INVALID'."""
        return Metaclass_MissionStatus.__constants['ERROR_TARGET_INVALID']

    @property
    def ERROR_HARDWARE_UNAVAILABLE(self):
        """Message constant 'ERROR_HARDWARE_UNAVAILABLE'."""
        return Metaclass_MissionStatus.__constants['ERROR_HARDWARE_UNAVAILABLE']

    @property
    def ERROR_NAV2_UNAVAILABLE(self):
        """Message constant 'ERROR_NAV2_UNAVAILABLE'."""
        return Metaclass_MissionStatus.__constants['ERROR_NAV2_UNAVAILABLE']

    @property
    def ERROR_NAV2_REJECTED(self):
        """Message constant 'ERROR_NAV2_REJECTED'."""
        return Metaclass_MissionStatus.__constants['ERROR_NAV2_REJECTED']

    @property
    def ERROR_NAV2_FAILED(self):
        """Message constant 'ERROR_NAV2_FAILED'."""
        return Metaclass_MissionStatus.__constants['ERROR_NAV2_FAILED']

    @property
    def ERROR_NAVIGATION_TIMEOUT(self):
        """Message constant 'ERROR_NAVIGATION_TIMEOUT'."""
        return Metaclass_MissionStatus.__constants['ERROR_NAVIGATION_TIMEOUT']

    @property
    def ERROR_CRITICAL_BATTERY(self):
        """Message constant 'ERROR_CRITICAL_BATTERY'."""
        return Metaclass_MissionStatus.__constants['ERROR_CRITICAL_BATTERY']

    @property
    def ERROR_SAFETY_STOP(self):
        """Message constant 'ERROR_SAFETY_STOP'."""
        return Metaclass_MissionStatus.__constants['ERROR_SAFETY_STOP']

    @property
    def ERROR_NAVIGATION_STALLED(self):
        """Message constant 'ERROR_NAVIGATION_STALLED'."""
        return Metaclass_MissionStatus.__constants['ERROR_NAVIGATION_STALLED']

    @property
    def ERROR_CANCELED(self):
        """Message constant 'ERROR_CANCELED'."""
        return Metaclass_MissionStatus.__constants['ERROR_CANCELED']

    @property
    def ERROR_CONTROL_REJECTED(self):
        """Message constant 'ERROR_CONTROL_REJECTED'."""
        return Metaclass_MissionStatus.__constants['ERROR_CONTROL_REJECTED']


class MissionStatus(metaclass=Metaclass_MissionStatus):
    """
    Message class 'MissionStatus'.

    Constants:
      STATE_IDLE
      STATE_RUNNING
      STATE_PAUSED
      STATE_COMPLETED
      STATE_CANCELED
      STATE_FAILED
      STATE_REJECTED
      ERROR_NONE
      ERROR_BUSY
      ERROR_ODOMETRY_UNAVAILABLE
      ERROR_MAP_UNAVAILABLE
      ERROR_LOCALIZATION_UNAVAILABLE
      ERROR_LOW_BATTERY
      ERROR_TARGET_INVALID
      ERROR_HARDWARE_UNAVAILABLE
      ERROR_NAV2_UNAVAILABLE
      ERROR_NAV2_REJECTED
      ERROR_NAV2_FAILED
      ERROR_NAVIGATION_TIMEOUT
      ERROR_CRITICAL_BATTERY
      ERROR_SAFETY_STOP
      ERROR_NAVIGATION_STALLED
      ERROR_CANCELED
      ERROR_CONTROL_REJECTED
    """

    __slots__ = [
        '_mission_id',
        '_state',
        '_state_label',
        '_stage',
        '_progress',
        '_error_code',
        '_error_message',
        '_retry_count',
        '_current_pose',
        '_stamp',
    ]

    _fields_and_field_types = {
        'mission_id': 'string',
        'state': 'uint8',
        'state_label': 'string',
        'stage': 'string',
        'progress': 'float',
        'error_code': 'uint16',
        'error_message': 'string',
        'retry_count': 'uint16',
        'current_pose': 'geometry_msgs/Pose2D',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint16'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('uint16'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['geometry_msgs', 'msg'], 'Pose2D'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.mission_id = kwargs.get('mission_id', str())
        self.state = kwargs.get('state', int())
        self.state_label = kwargs.get('state_label', str())
        self.stage = kwargs.get('stage', str())
        self.progress = kwargs.get('progress', float())
        self.error_code = kwargs.get('error_code', int())
        self.error_message = kwargs.get('error_message', str())
        self.retry_count = kwargs.get('retry_count', int())
        from geometry_msgs.msg import Pose2D
        self.current_pose = kwargs.get('current_pose', Pose2D())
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
        if self.mission_id != other.mission_id:
            return False
        if self.state != other.state:
            return False
        if self.state_label != other.state_label:
            return False
        if self.stage != other.stage:
            return False
        if self.progress != other.progress:
            return False
        if self.error_code != other.error_code:
            return False
        if self.error_message != other.error_message:
            return False
        if self.retry_count != other.retry_count:
            return False
        if self.current_pose != other.current_pose:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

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
    def progress(self):
        """Message field 'progress'."""
        return self._progress

    @progress.setter
    def progress(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'progress' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'progress' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._progress = value

    @builtins.property
    def error_code(self):
        """Message field 'error_code'."""
        return self._error_code

    @error_code.setter
    def error_code(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'error_code' field must be of type 'int'"
            assert value >= 0 and value < 65536, \
                "The 'error_code' field must be an unsigned integer in [0, 65535]"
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
    def retry_count(self):
        """Message field 'retry_count'."""
        return self._retry_count

    @retry_count.setter
    def retry_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'retry_count' field must be of type 'int'"
            assert value >= 0 and value < 65536, \
                "The 'retry_count' field must be an unsigned integer in [0, 65535]"
        self._retry_count = value

    @builtins.property
    def current_pose(self):
        """Message field 'current_pose'."""
        return self._current_pose

    @current_pose.setter
    def current_pose(self, value):
        if __debug__:
            from geometry_msgs.msg import Pose2D
            assert \
                isinstance(value, Pose2D), \
                "The 'current_pose' field must be a sub message of type 'Pose2D'"
        self._current_pose = value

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
