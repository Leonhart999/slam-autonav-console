# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:srv/CaptureConfiguration.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_CaptureConfiguration_Request(type):
    """Metaclass of message 'CaptureConfiguration_Request'."""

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
                'warehouse_robot_interfaces.srv.CaptureConfiguration_Request')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__capture_configuration__request
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__capture_configuration__request
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__capture_configuration__request
            cls._TYPE_SUPPORT = module.type_support_msg__srv__capture_configuration__request
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__capture_configuration__request

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class CaptureConfiguration_Request(metaclass=Metaclass_CaptureConfiguration_Request):
    """Message class 'CaptureConfiguration_Request'."""

    __slots__ = [
        '_reason',
        '_output_dir',
    ]

    _fields_and_field_types = {
        'reason': 'string',
        'output_dir': 'string',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.reason = kwargs.get('reason', str())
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
        if self.reason != other.reason:
            return False
        if self.output_dir != other.output_dir:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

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

# already imported above
# import rosidl_parser.definition


class Metaclass_CaptureConfiguration_Response(type):
    """Metaclass of message 'CaptureConfiguration_Response'."""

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
                'warehouse_robot_interfaces.srv.CaptureConfiguration_Response')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__capture_configuration__response
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__capture_configuration__response
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__capture_configuration__response
            cls._TYPE_SUPPORT = module.type_support_msg__srv__capture_configuration__response
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__capture_configuration__response

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class CaptureConfiguration_Response(metaclass=Metaclass_CaptureConfiguration_Response):
    """Message class 'CaptureConfiguration_Response'."""

    __slots__ = [
        '_success',
        '_snapshot_id',
        '_snapshot_path',
        '_configuration_checksum',
        '_message',
    ]

    _fields_and_field_types = {
        'success': 'boolean',
        'snapshot_id': 'string',
        'snapshot_path': 'string',
        'configuration_checksum': 'string',
        'message': 'string',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.success = kwargs.get('success', bool())
        self.snapshot_id = kwargs.get('snapshot_id', str())
        self.snapshot_path = kwargs.get('snapshot_path', str())
        self.configuration_checksum = kwargs.get('configuration_checksum', str())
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
        if self.success != other.success:
            return False
        if self.snapshot_id != other.snapshot_id:
            return False
        if self.snapshot_path != other.snapshot_path:
            return False
        if self.configuration_checksum != other.configuration_checksum:
            return False
        if self.message != other.message:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def success(self):
        """Message field 'success'."""
        return self._success

    @success.setter
    def success(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'success' field must be of type 'bool'"
        self._success = value

    @builtins.property
    def snapshot_id(self):
        """Message field 'snapshot_id'."""
        return self._snapshot_id

    @snapshot_id.setter
    def snapshot_id(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'snapshot_id' field must be of type 'str'"
        self._snapshot_id = value

    @builtins.property
    def snapshot_path(self):
        """Message field 'snapshot_path'."""
        return self._snapshot_path

    @snapshot_path.setter
    def snapshot_path(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'snapshot_path' field must be of type 'str'"
        self._snapshot_path = value

    @builtins.property
    def configuration_checksum(self):
        """Message field 'configuration_checksum'."""
        return self._configuration_checksum

    @configuration_checksum.setter
    def configuration_checksum(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'configuration_checksum' field must be of type 'str'"
        self._configuration_checksum = value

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


class Metaclass_CaptureConfiguration(type):
    """Metaclass of service 'CaptureConfiguration'."""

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
                'warehouse_robot_interfaces.srv.CaptureConfiguration')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._TYPE_SUPPORT = module.type_support_srv__srv__capture_configuration

            from warehouse_robot_interfaces.srv import _capture_configuration
            if _capture_configuration.Metaclass_CaptureConfiguration_Request._TYPE_SUPPORT is None:
                _capture_configuration.Metaclass_CaptureConfiguration_Request.__import_type_support__()
            if _capture_configuration.Metaclass_CaptureConfiguration_Response._TYPE_SUPPORT is None:
                _capture_configuration.Metaclass_CaptureConfiguration_Response.__import_type_support__()


class CaptureConfiguration(metaclass=Metaclass_CaptureConfiguration):
    from warehouse_robot_interfaces.srv._capture_configuration import CaptureConfiguration_Request as Request
    from warehouse_robot_interfaces.srv._capture_configuration import CaptureConfiguration_Response as Response

    def __init__(self):
        raise NotImplementedError('Service classes can not be instantiated')
