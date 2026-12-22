# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/ConfigurationSnapshot.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ConfigurationSnapshot(type):
    """Metaclass of message 'ConfigurationSnapshot'."""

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
                'warehouse_robot_interfaces.msg.ConfigurationSnapshot')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__configuration_snapshot
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__configuration_snapshot
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__configuration_snapshot
            cls._TYPE_SUPPORT = module.type_support_msg__msg__configuration_snapshot
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__configuration_snapshot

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


class ConfigurationSnapshot(metaclass=Metaclass_ConfigurationSnapshot):
    """Message class 'ConfigurationSnapshot'."""

    __slots__ = [
        '_snapshot_id',
        '_schema_version',
        '_software_version',
        '_git_commit',
        '_run_mode',
        '_profile_name',
        '_map_id',
        '_map_checksum',
        '_configuration_checksum',
        '_snapshot_path',
        '_stamp',
    ]

    _fields_and_field_types = {
        'snapshot_id': 'string',
        'schema_version': 'string',
        'software_version': 'string',
        'git_commit': 'string',
        'run_mode': 'string',
        'profile_name': 'string',
        'map_id': 'string',
        'map_checksum': 'string',
        'configuration_checksum': 'string',
        'snapshot_path': 'string',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.snapshot_id = kwargs.get('snapshot_id', str())
        self.schema_version = kwargs.get('schema_version', str())
        self.software_version = kwargs.get('software_version', str())
        self.git_commit = kwargs.get('git_commit', str())
        self.run_mode = kwargs.get('run_mode', str())
        self.profile_name = kwargs.get('profile_name', str())
        self.map_id = kwargs.get('map_id', str())
        self.map_checksum = kwargs.get('map_checksum', str())
        self.configuration_checksum = kwargs.get('configuration_checksum', str())
        self.snapshot_path = kwargs.get('snapshot_path', str())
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
        if self.snapshot_id != other.snapshot_id:
            return False
        if self.schema_version != other.schema_version:
            return False
        if self.software_version != other.software_version:
            return False
        if self.git_commit != other.git_commit:
            return False
        if self.run_mode != other.run_mode:
            return False
        if self.profile_name != other.profile_name:
            return False
        if self.map_id != other.map_id:
            return False
        if self.map_checksum != other.map_checksum:
            return False
        if self.configuration_checksum != other.configuration_checksum:
            return False
        if self.snapshot_path != other.snapshot_path:
            return False
        if self.stamp != other.stamp:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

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
    def schema_version(self):
        """Message field 'schema_version'."""
        return self._schema_version

    @schema_version.setter
    def schema_version(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'schema_version' field must be of type 'str'"
        self._schema_version = value

    @builtins.property
    def software_version(self):
        """Message field 'software_version'."""
        return self._software_version

    @software_version.setter
    def software_version(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'software_version' field must be of type 'str'"
        self._software_version = value

    @builtins.property
    def git_commit(self):
        """Message field 'git_commit'."""
        return self._git_commit

    @git_commit.setter
    def git_commit(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'git_commit' field must be of type 'str'"
        self._git_commit = value

    @builtins.property
    def run_mode(self):
        """Message field 'run_mode'."""
        return self._run_mode

    @run_mode.setter
    def run_mode(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'run_mode' field must be of type 'str'"
        self._run_mode = value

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
