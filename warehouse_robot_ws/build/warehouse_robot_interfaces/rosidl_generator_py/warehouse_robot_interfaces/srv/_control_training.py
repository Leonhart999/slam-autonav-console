# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:srv/ControlTraining.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ControlTraining_Request(type):
    """Metaclass of message 'ControlTraining_Request'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'START': 1,
        'COMPLETE_STEP': 2,
        'EVALUATE': 3,
        'RESET': 4,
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
                'warehouse_robot_interfaces.srv.ControlTraining_Request')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__control_training__request
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__control_training__request
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__control_training__request
            cls._TYPE_SUPPORT = module.type_support_msg__srv__control_training__request
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__control_training__request

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
            'START': cls.__constants['START'],
            'COMPLETE_STEP': cls.__constants['COMPLETE_STEP'],
            'EVALUATE': cls.__constants['EVALUATE'],
            'RESET': cls.__constants['RESET'],
        }

    @property
    def START(self):
        """Message constant 'START'."""
        return Metaclass_ControlTraining_Request.__constants['START']

    @property
    def COMPLETE_STEP(self):
        """Message constant 'COMPLETE_STEP'."""
        return Metaclass_ControlTraining_Request.__constants['COMPLETE_STEP']

    @property
    def EVALUATE(self):
        """Message constant 'EVALUATE'."""
        return Metaclass_ControlTraining_Request.__constants['EVALUATE']

    @property
    def RESET(self):
        """Message constant 'RESET'."""
        return Metaclass_ControlTraining_Request.__constants['RESET']


class ControlTraining_Request(metaclass=Metaclass_ControlTraining_Request):
    """
    Message class 'ControlTraining_Request'.

    Constants:
      START
      COMPLETE_STEP
      EVALUATE
      RESET
    """

    __slots__ = [
        '_experiment_id',
        '_command',
        '_student_id',
        '_class_batch',
        '_evidence_json',
        '_output_dir',
    ]

    _fields_and_field_types = {
        'experiment_id': 'string',
        'command': 'uint8',
        'student_id': 'string',
        'class_batch': 'string',
        'evidence_json': 'string',
        'output_dir': 'string',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.experiment_id = kwargs.get('experiment_id', str())
        self.command = kwargs.get('command', int())
        self.student_id = kwargs.get('student_id', str())
        self.class_batch = kwargs.get('class_batch', str())
        self.evidence_json = kwargs.get('evidence_json', str())
        self.output_dir = kwargs.get('output_dir', str())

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
        if self.command != other.command:
            return False
        if self.student_id != other.student_id:
            return False
        if self.class_batch != other.class_batch:
            return False
        if self.evidence_json != other.evidence_json:
            return False
        if self.output_dir != other.output_dir:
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
    def command(self):
        """Message field 'command'."""
        return self._command

    @command.setter
    def command(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'command' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'command' field must be an unsigned integer in [0, 255]"
        self._command = value

    @builtins.property
    def student_id(self):
        """Message field 'student_id'."""
        return self._student_id

    @student_id.setter
    def student_id(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'student_id' field must be of type 'str'"
        self._student_id = value

    @builtins.property
    def class_batch(self):
        """Message field 'class_batch'."""
        return self._class_batch

    @class_batch.setter
    def class_batch(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'class_batch' field must be of type 'str'"
        self._class_batch = value

    @builtins.property
    def evidence_json(self):
        """Message field 'evidence_json'."""
        return self._evidence_json

    @evidence_json.setter
    def evidence_json(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'evidence_json' field must be of type 'str'"
        self._evidence_json = value

    @builtins.property
    def output_dir(self):
        """Message field 'output_dir'."""
        return self._output_dir

    @output_dir.setter
    def output_dir(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'output_dir' field must be of type 'str'"
        self._output_dir = value


# Import statements for member types

# already imported above
# import builtins

import math  # noqa: E402, I100

# already imported above
# import rosidl_parser.definition


class Metaclass_ControlTraining_Response(type):
    """Metaclass of message 'ControlTraining_Response'."""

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
                'warehouse_robot_interfaces.srv.ControlTraining_Response')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__control_training__response
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__control_training__response
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__control_training__response
            cls._TYPE_SUPPORT = module.type_support_msg__srv__control_training__response
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__control_training__response

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ControlTraining_Response(metaclass=Metaclass_ControlTraining_Response):
    """Message class 'ControlTraining_Response'."""

    __slots__ = [
        '_accepted',
        '_state',
        '_score',
        '_result_path',
        '_message',
    ]

    _fields_and_field_types = {
        'accepted': 'boolean',
        'state': 'uint8',
        'score': 'float',
        'result_path': 'string',
        'message': 'string',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.accepted = kwargs.get('accepted', bool())
        self.state = kwargs.get('state', int())
        self.score = kwargs.get('score', float())
        self.result_path = kwargs.get('result_path', str())
        self.message = kwargs.get('message', str())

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
        if self.accepted != other.accepted:
            return False
        if self.state != other.state:
            return False
        if self.score != other.score:
            return False
        if self.result_path != other.result_path:
            return False
        if self.message != other.message:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def accepted(self):
        """Message field 'accepted'."""
        return self._accepted

    @accepted.setter
    def accepted(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'accepted' field must be of type 'bool'"
        self._accepted = value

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
    def message(self):
        """Message field 'message'."""
        return self._message

    @message.setter
    def message(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'message' field must be of type 'str'"
        self._message = value


class Metaclass_ControlTraining(type):
    """Metaclass of service 'ControlTraining'."""

    _TYPE_SUPPORT = None

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('warehouse_robot_interfaces')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'warehouse_robot_interfaces.srv.ControlTraining')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._TYPE_SUPPORT = module.type_support_srv__srv__control_training

            from warehouse_robot_interfaces.srv import _control_training
            if _control_training.Metaclass_ControlTraining_Request._TYPE_SUPPORT is None:
                _control_training.Metaclass_ControlTraining_Request.__import_type_support__()
            if _control_training.Metaclass_ControlTraining_Response._TYPE_SUPPORT is None:
                _control_training.Metaclass_ControlTraining_Response.__import_type_support__()


class ControlTraining(metaclass=Metaclass_ControlTraining):
    from warehouse_robot_interfaces.srv._control_training import ControlTraining_Request as Request
    from warehouse_robot_interfaces.srv._control_training import ControlTraining_Response as Response

    def __init__(self):
        raise NotImplementedError('Service classes can not be instantiated')
