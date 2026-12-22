# generated from rosidl_generator_py/resource/_idl.py.em
# with input from warehouse_robot_interfaces:msg/MissionMetrics.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_MissionMetrics(type):
    """Metaclass of message 'MissionMetrics'."""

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
                'warehouse_robot_interfaces.msg.MissionMetrics')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__mission_metrics
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__mission_metrics
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__mission_metrics
            cls._TYPE_SUPPORT = module.type_support_msg__msg__mission_metrics
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__mission_metrics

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


class MissionMetrics(metaclass=Metaclass_MissionMetrics):
    """Message class 'MissionMetrics'."""

    __slots__ = [
        '_mission_id',
        '_final_state',
        '_error_code',
        '_duration_sec',
        '_distance_m',
        '_safety_event_count',
        '_retry_count',
        '_scenario_name',
        '_map_id',
        '_map_checksum',
        '_configuration_id',
        '_configuration_checksum',
        '_run_mode',
        '_hardware_profile',
        '_recovery_count',
        '_fault_seed',
        '_transport_dropped_count',
        '_stamp',
    ]

    _fields_and_field_types = {
        'mission_id': 'string',
        'final_state': 'string',
        'error_code': 'uint16',
        'duration_sec': 'double',
        'distance_m': 'double',
        'safety_event_count': 'uint32',
        'retry_count': 'uint32',
        'scenario_name': 'string',
        'map_id': 'string',
        'map_checksum': 'string',
        'configuration_id': 'string',
        'configuration_checksum': 'string',
        'run_mode': 'string',
        'hardware_profile': 'string',
        'recovery_count': 'uint32',
        'fault_seed': 'uint64',
        'transport_dropped_count': 'uint64',
        'stamp': 'builtin_interfaces/Time',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('uint16'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.UnboundedString(),  # noqa: E501
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint64'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['builtin_interfaces', 'msg'], 'Time'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.mission_id = kwargs.get('mission_id', str())
        self.final_state = kwargs.get('final_state', str())
        self.error_code = kwargs.get('error_code', int())
        self.duration_sec = kwargs.get('duration_sec', float())
        self.distance_m = kwargs.get('distance_m', float())
        self.safety_event_count = kwargs.get('safety_event_count', int())
        self.retry_count = kwargs.get('retry_count', int())
        self.scenario_name = kwargs.get('scenario_name', str())
        self.map_id = kwargs.get('map_id', str())
        self.map_checksum = kwargs.get('map_checksum', str())
        self.configuration_id = kwargs.get('configuration_id', str())
        self.configuration_checksum = kwargs.get('configuration_checksum', str())
        self.run_mode = kwargs.get('run_mode', str())
        self.hardware_profile = kwargs.get('hardware_profile', str())
        self.recovery_count = kwargs.get('recovery_count', int())
        self.fault_seed = kwargs.get('fault_seed', int())
        self.transport_dropped_count = kwargs.get('transport_dropped_count', int())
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
        if self.final_state != other.final_state:
            return False
        if self.error_code != other.error_code:
            return False
        if self.duration_sec != other.duration_sec:
            return False
        if self.distance_m != other.distance_m:
            return False
        if self.safety_event_count != other.safety_event_count:
            return False
        if self.retry_count != other.retry_count:
            return False
        if self.scenario_name != other.scenario_name:
            return False
        if self.map_id != other.map_id:
            return False
        if self.map_checksum != other.map_checksum:
            return False
        if self.configuration_id != other.configuration_id:
            return False
        if self.configuration_checksum != other.configuration_checksum:
            return False
        if self.run_mode != other.run_mode:
            return False
        if self.hardware_profile != other.hardware_profile:
            return False
        if self.recovery_count != other.recovery_count:
            return False
        if self.fault_seed != other.fault_seed:
            return False
        if self.transport_dropped_count != other.transport_dropped_count:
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
    def final_state(self):
        """Message field 'final_state'."""
        return self._final_state

    @final_state.setter
    def final_state(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'final_state' field must be of type 'str'"
        self._final_state = value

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
    def distance_m(self):
        """Message field 'distance_m'."""
        return self._distance_m

    @distance_m.setter
    def distance_m(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'distance_m' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'distance_m' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._distance_m = value

    @builtins.property
    def safety_event_count(self):
        """Message field 'safety_event_count'."""
        return self._safety_event_count

    @safety_event_count.setter
    def safety_event_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'safety_event_count' field must be of type 'int'"
            assert value >= 0 and value < 4294967296, \
                "The 'safety_event_count' field must be an unsigned integer in [0, 4294967295]"
        self._safety_event_count = value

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
            assert value >= 0 and value < 4294967296, \
                "The 'retry_count' field must be an unsigned integer in [0, 4294967295]"
        self._retry_count = value

    @builtins.property
    def scenario_name(self):
        """Message field 'scenario_name'."""
        return self._scenario_name

    @scenario_name.setter
    def scenario_name(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'scenario_name' field must be of type 'str'"
        self._scenario_name = value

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
    def configuration_id(self):
        """Message field 'configuration_id'."""
        return self._configuration_id

    @configuration_id.setter
    def configuration_id(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'configuration_id' field must be of type 'str'"
        self._configuration_id = value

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
    def hardware_profile(self):
        """Message field 'hardware_profile'."""
        return self._hardware_profile

    @hardware_profile.setter
    def hardware_profile(self, value):
        if __debug__:
            assert \
                isinstance(value, str), \
                "The 'hardware_profile' field must be of type 'str'"
        self._hardware_profile = value

    @builtins.property
    def recovery_count(self):
        """Message field 'recovery_count'."""
        return self._recovery_count

    @recovery_count.setter
    def recovery_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'recovery_count' field must be of type 'int'"
            assert value >= 0 and value < 4294967296, \
                "The 'recovery_count' field must be an unsigned integer in [0, 4294967295]"
        self._recovery_count = value

    @builtins.property
    def fault_seed(self):
        """Message field 'fault_seed'."""
        return self._fault_seed

    @fault_seed.setter
    def fault_seed(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'fault_seed' field must be of type 'int'"
            assert value >= 0 and value < 18446744073709551616, \
                "The 'fault_seed' field must be an unsigned integer in [0, 18446744073709551615]"
        self._fault_seed = value

    @builtins.property
    def transport_dropped_count(self):
        """Message field 'transport_dropped_count'."""
        return self._transport_dropped_count

    @transport_dropped_count.setter
    def transport_dropped_count(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'transport_dropped_count' field must be of type 'int'"
            assert value >= 0 and value < 18446744073709551616, \
                "The 'transport_dropped_count' field must be an unsigned integer in [0, 18446744073709551615]"
        self._transport_dropped_count = value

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
