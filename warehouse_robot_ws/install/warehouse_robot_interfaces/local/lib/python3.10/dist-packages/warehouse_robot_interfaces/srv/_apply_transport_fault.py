# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:srv/ApplyTransportFault.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ApplyTransportFault_Request(type):
    """Metaclass of message 'ApplyTransportFault_Request'."""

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
                'warehouse_robot_interfaces.srv.ApplyTransportFault_Request')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__apply_transport_fault__request
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__apply_transport_fault__request
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__apply_transport_fault__request
            cls._TYPE_SUPPORT = module.type_support_msg__srv__apply_transport_fault__request
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__apply_transport_fault__request

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ApplyTransportFault_Request(metaclass=Metaclass_ApplyTransportFault_Request):
    """Message class 'ApplyTransportFault_Request'."""

    __slots__ = [
        '_target',
        '_fault_type',
        '_value',
        '_duration_sec',
        '_seed',
    ]

    _fields_and_field_types = {
        'target': 'string',
        'fault_type': 'string',
        'value': 'double',
        'duration_sec': 'double',
        'seed': 'uint64',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.target = kwargs.get('target', str())
        self.fault_type = kwargs.get('fault_type', str())
        self.value = kwargs.get('value', float())
        self.duration_sec = kwargs.get('duration_sec', float())
        self.seed = kwargs.get('seed', int())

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
        if self.value != other.value:
            return False
        if self.duration_sec != other.duration_sec:
            return False
        if self.seed != other.seed:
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


# Import statements for member types

# already imported above
# import builtins

# already imported above
# import rosidl_parser.definition


class Metaclass_ApplyTransportFault_Response(type):
    """Metaclass of message 'ApplyTransportFault_Response'."""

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
                'warehouse_robot_interfaces.srv.ApplyTransportFault_Response')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__apply_transport_fault__response
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__apply_transport_fault__response
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__apply_transport_fault__response
            cls._TYPE_SUPPORT = module.type_support_msg__srv__apply_transport_fault__response
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__apply_transport_fault__response

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ApplyTransportFault_Response(metaclass=Metaclass_ApplyTransportFault_Response):
    """Message class 'ApplyTransportFault_Response'."""

    __slots__ = [
        '_accepted',
        '_message',
    ]

    _fields_and_field_types = {
        'accepted': 'boolean',
        'message': 'string',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.accepted = kwargs.get('accepted', bool())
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


class Metaclass_ApplyTransportFault(type):
    """Metaclass of service 'ApplyTransportFault'."""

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
                'warehouse_robot_interfaces.srv.ApplyTransportFault')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._TYPE_SUPPORT = module.type_support_srv__srv__apply_transport_fault

            from warehouse_robot_interfaces.srv import _apply_transport_fault
            if _apply_transport_fault.Metaclass_ApplyTransportFault_Request._TYPE_SUPPORT is None:
                _apply_transport_fault.Metaclass_ApplyTransportFault_Request.__import_type_support__()
            if _apply_transport_fault.Metaclass_ApplyTransportFault_Response._TYPE_SUPPORT is None:
                _apply_transport_fault.Metaclass_ApplyTransportFault_Response.__import_type_support__()


class ApplyTransportFault(metaclass=Metaclass_ApplyTransportFault):
    from warehouse_robot_interfaces.srv._apply_transport_fault import ApplyTransportFault_Request as Request
    from warehouse_robot_interfaces.srv._apply_transport_fault import ApplyTransportFault_Response as Response

    def __init__(self):
        raise NotImplementedError('Service classes can not be instantiated')
