# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/TrainingStatus.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_TrainingStatus(type):
    """Metaclass of message 'TrainingStatus'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'STATE_IDLE': 0,
        'STATE_PREPARING': 1,
        'STATE_RUNNING': 2,
        'STATE_EVALUATING': 3,
        'STATE_PASSED': 4,
        'STATE_FAILED': 5,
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
                'warehouse_robot_interfaces.msg.TrainingStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__training_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__training_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__training_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__training_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__training_status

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
            'STATE_PREPARING': cls.__constants['STATE_PREPARING'],
            'STATE_RUNNING': cls.__constants['STATE_RUNNING'],
            'STATE_EVALUATING': cls.__constants['STATE_EVALUATING'],
            'STATE_PASSED': cls.__constants['STATE_PASSED'],
            'STATE_FAILED': cls.__constants['STATE_FAILED'],
        }

    @property
    def STATE_IDLE(self):
        """Message constant 'STATE_IDLE'."""
        return Metaclass_TrainingStatus.__constants['STATE_IDLE']

    @property
    def STATE_PREPARING(self):
        """Message constant 'STATE_PREPARING'."""
        return Metaclass_TrainingStatus.__constants['STATE_PREPARING']

    @property
    def STATE_RUNNING(self):
        """Message constant 'STATE_RUNNING'."""
        return Metaclass_TrainingStatus.__constants['STATE_RUNNING']

    @property
    def STATE_EVALUATING(self):
        """Message constant 'STATE_EVALUATING'."""
        return Metaclass_TrainingStatus.__constants['STATE_EVALUATING']

    @property
    def STATE_PASSED(self):
        """Message constant 'STATE_PASSED'."""
        return Metaclass_TrainingStatus.__constants['STATE_PASSED']

    @property
    def STATE_FAILED(self):
        """Message constant 'STATE_FAILED'."""
        return Metaclass_TrainingStatus.__constants['STATE_FAILED']


class TrainingStatus(metaclass=Metaclass_TrainingStatus):
    """
    Message class 'TrainingStatus'.

    Constants:
      STATE_IDLE
      STATE_PREPARING
      STATE_RUNNING
      STATE_EVALUATING
      STATE_PASSED
      STATE_FAILED
    """

    __slots__ = [
        '_experiment_id',
        '_experiment_name',
        '_state',
        '_state_label',
        '_current_step',
        '_progress',
        '_score',
        '_result_path',
        '_stamp',
    ]

    _fields_and_field_types = {
        'experiment_id': 'string',
        'experiment_name': 'string',
        'state': 'uint8',
        'state_label': 'string',
        'current_step': 'string',
        'progress': 'float',
        'score': 'float',
        'result_path': 'string',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.experiment_id = kwargs.get('experiment_id', str())
        self.experiment_name = kwargs.get('experiment_name', str())
        self.state = kwargs.get('state', int())
        self.state_label = kwargs.get('state_label', str())
        self.current_step = kwargs.get('current_step', str())
        self.progress = kwargs.get('progress', float())
        self.score = kwargs.get('score', float())
        self.result_path = kwargs.get('result_path', str())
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
        if self.experiment_id != other.experiment_id:
            return False
        if self.experiment_name != other.experiment_name:
            return False
        if self.state != other.state:
            return False
        if self.state_label != other.state_label:
            return False
        if self.current_step != other.current_step:
            return False
        if self.progress != other.progress:
            return False
        if self.score != other.score:
            return False
        if self.result_path != other.result_path:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def experiment_id(self):
        """Message field 'experiment_id'."""
        return self._experiment_id

    @experiment_id.setter
    def experiment_id(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'experiment_id' field must be of type 'str'"
        self._experiment_id = value

    @builtins.property
    def experiment_name(self):
        """Message field 'experiment_name'."""
        return self._experiment_name

    @experiment_name.setter
    def experiment_name(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'experiment_name' field must be of type 'str'"
        self._experiment_name = value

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
    def current_step(self):
        """Message field 'current_step'."""
        return self._current_step

    @current_step.setter
    def current_step(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'current_step' field must be of type 'str'"
        self._current_step = value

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
    def score(self):
        """Message field 'score'."""
        return self._score

    @score.setter
    def score(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'score' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'score' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._score = value

    @builtins.property
    def result_path(self):
        """Message field 'result_path'."""
        return self._result_path

    @result_path.setter
    def result_path(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'result_path' field must be of type 'str'"
        self._result_path = value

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
