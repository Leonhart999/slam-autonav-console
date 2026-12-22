#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__FaultState() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__FaultState__init(msg: *mut FaultState) -> bool;
    fn warehouse_robot_interfaces__msg__FaultState__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<FaultState>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__FaultState__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<FaultState>);
    fn warehouse_robot_interfaces__msg__FaultState__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<FaultState>, out_seq: *mut rosidl_runtime_rs::Sequence<FaultState>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__FaultState
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct FaultState {

    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub value: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub active: bool,

}



impl Default for FaultState {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__FaultState__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__FaultState__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for FaultState {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__FaultState__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__FaultState__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__FaultState__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for FaultState {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for FaultState where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/FaultState";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__FaultState() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__HardwareStatus() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__HardwareStatus__init(msg: *mut HardwareStatus) -> bool;
    fn warehouse_robot_interfaces__msg__HardwareStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<HardwareStatus>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__HardwareStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<HardwareStatus>);
    fn warehouse_robot_interfaces__msg__HardwareStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<HardwareStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<HardwareStatus>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__HardwareStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct HardwareStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mode: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub mode_label: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub profile_name: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub ready: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub capabilities: rosidl_runtime_rs::Sequence<rosidl_runtime_rs::String>,


    // This member is not documented.
    #[allow(missing_docs)]
    pub missing_requirements: rosidl_runtime_rs::Sequence<rosidl_runtime_rs::String>,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_code: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_message: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}

impl HardwareStatus {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const MODE_UNKNOWN: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const MODE_SIL: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const MODE_GAZEBO: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const MODE_HARDWARE: u8 = 3;

}


impl Default for HardwareStatus {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__HardwareStatus__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__HardwareStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for HardwareStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__HardwareStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__HardwareStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__HardwareStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for HardwareStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for HardwareStatus where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/HardwareStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__HardwareStatus() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__LocalizationStatus() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__LocalizationStatus__init(msg: *mut LocalizationStatus) -> bool;
    fn warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<LocalizationStatus>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<LocalizationStatus>);
    fn warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<LocalizationStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<LocalizationStatus>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__LocalizationStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct LocalizationStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub localized: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state_label: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub position_variance: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub yaw_variance: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub data_age_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_checksum: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}

impl LocalizationStatus {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_UNINITIALIZED: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_INITIALIZING: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_LOCALIZED: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_STALE: u8 = 3;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_UNCERTAIN: u8 = 4;

}


impl Default for LocalizationStatus {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__LocalizationStatus__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__LocalizationStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for LocalizationStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__LocalizationStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for LocalizationStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for LocalizationStatus where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/LocalizationStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__LocalizationStatus() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__ConfigurationSnapshot() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__ConfigurationSnapshot__init(msg: *mut ConfigurationSnapshot) -> bool;
    fn warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ConfigurationSnapshot>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ConfigurationSnapshot>);
    fn warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ConfigurationSnapshot>, out_seq: *mut rosidl_runtime_rs::Sequence<ConfigurationSnapshot>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__ConfigurationSnapshot
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ConfigurationSnapshot {

    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub schema_version: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub software_version: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub git_commit: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub run_mode: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub profile_name: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_checksum: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_checksum: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_path: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}



impl Default for ConfigurationSnapshot {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__ConfigurationSnapshot__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__ConfigurationSnapshot__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ConfigurationSnapshot {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__ConfigurationSnapshot__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ConfigurationSnapshot {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ConfigurationSnapshot where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/ConfigurationSnapshot";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__ConfigurationSnapshot() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__MissionMetrics() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__MissionMetrics__init(msg: *mut MissionMetrics) -> bool;
    fn warehouse_robot_interfaces__msg__MissionMetrics__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<MissionMetrics>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__MissionMetrics__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<MissionMetrics>);
    fn warehouse_robot_interfaces__msg__MissionMetrics__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<MissionMetrics>, out_seq: *mut rosidl_runtime_rs::Sequence<MissionMetrics>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__MissionMetrics
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct MissionMetrics {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub final_state: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_code: u16,


    // This member is not documented.
    #[allow(missing_docs)]
    pub duration_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub distance_m: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub safety_event_count: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub retry_count: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub scenario_name: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_checksum: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_checksum: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub run_mode: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub hardware_profile: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub recovery_count: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_seed: u64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub transport_dropped_count: u64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}



impl Default for MissionMetrics {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__MissionMetrics__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__MissionMetrics__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for MissionMetrics {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__MissionMetrics__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__MissionMetrics__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__MissionMetrics__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for MissionMetrics {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for MissionMetrics where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/MissionMetrics";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__MissionMetrics() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__MissionStatus() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__MissionStatus__init(msg: *mut MissionStatus) -> bool;
    fn warehouse_robot_interfaces__msg__MissionStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<MissionStatus>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__MissionStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<MissionStatus>);
    fn warehouse_robot_interfaces__msg__MissionStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<MissionStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<MissionStatus>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__MissionStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct MissionStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state_label: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stage: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub progress: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_code: u16,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_message: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub retry_count: u16,


    // This member is not documented.
    #[allow(missing_docs)]
    pub current_pose: geometry_msgs::msg::rmw::Pose2D,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}

impl MissionStatus {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_IDLE: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_RUNNING: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_PAUSED: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_COMPLETED: u8 = 3;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_CANCELED: u8 = 4;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_FAILED: u8 = 5;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_REJECTED: u8 = 6;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_NONE: u16 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_BUSY: u16 = 100;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_ODOMETRY_UNAVAILABLE: u16 = 101;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_MAP_UNAVAILABLE: u16 = 102;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_LOCALIZATION_UNAVAILABLE: u16 = 103;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_LOW_BATTERY: u16 = 104;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_TARGET_INVALID: u16 = 105;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_HARDWARE_UNAVAILABLE: u16 = 106;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_NAV2_UNAVAILABLE: u16 = 200;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_NAV2_REJECTED: u16 = 201;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_NAV2_FAILED: u16 = 202;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_NAVIGATION_TIMEOUT: u16 = 203;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_CRITICAL_BATTERY: u16 = 204;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_SAFETY_STOP: u16 = 205;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_NAVIGATION_STALLED: u16 = 206;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_CANCELED: u16 = 300;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ERROR_CONTROL_REJECTED: u16 = 301;

}


impl Default for MissionStatus {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__MissionStatus__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__MissionStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for MissionStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__MissionStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__MissionStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__MissionStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for MissionStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for MissionStatus where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/MissionStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__MissionStatus() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__RecoveryStatus() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__RecoveryStatus__init(msg: *mut RecoveryStatus) -> bool;
    fn warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RecoveryStatus>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RecoveryStatus>);
    fn warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RecoveryStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<RecoveryStatus>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__RecoveryStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RecoveryStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state_label: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stage: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub strategy: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub attempt: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub maximum_attempts: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub trigger_error_code: u16,


    // This member is not documented.
    #[allow(missing_docs)]
    pub reason: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}

impl RecoveryStatus {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_IDLE: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_RUNNING: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_SUCCEEDED: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_FAILED: u8 = 3;

}


impl Default for RecoveryStatus {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__RecoveryStatus__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__RecoveryStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RecoveryStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__RecoveryStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RecoveryStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RecoveryStatus where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/RecoveryStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__RecoveryStatus() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__SafetyStatus() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__SafetyStatus__init(msg: *mut SafetyStatus) -> bool;
    fn warehouse_robot_interfaces__msg__SafetyStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<SafetyStatus>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__SafetyStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<SafetyStatus>);
    fn warehouse_robot_interfaces__msg__SafetyStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<SafetyStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<SafetyStatus>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__SafetyStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SafetyStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub command_allowed: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub latched: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub reason: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub emergency_stop: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub bumper_pressed: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub localization_required: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub scan_age_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub odom_age_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub battery_age_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub localization_age_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}



impl Default for SafetyStatus {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__SafetyStatus__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__SafetyStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for SafetyStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__SafetyStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__SafetyStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__SafetyStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for SafetyStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for SafetyStatus where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/SafetyStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__SafetyStatus() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__SystemMetrics() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__SystemMetrics__init(msg: *mut SystemMetrics) -> bool;
    fn warehouse_robot_interfaces__msg__SystemMetrics__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<SystemMetrics>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__SystemMetrics__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<SystemMetrics>);
    fn warehouse_robot_interfaces__msg__SystemMetrics__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<SystemMetrics>, out_seq: *mut rosidl_runtime_rs::Sequence<SystemMetrics>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__SystemMetrics
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SystemMetrics {

    // This member is not documented.
    #[allow(missing_docs)]
    pub node_name: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub process_cpu_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub resident_memory_mib: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub publish_frequency_hz: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}



impl Default for SystemMetrics {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__SystemMetrics__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__SystemMetrics__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for SystemMetrics {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__SystemMetrics__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__SystemMetrics__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__SystemMetrics__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for SystemMetrics {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for SystemMetrics where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/SystemMetrics";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__SystemMetrics() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__TrainingStatus() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__TrainingStatus__init(msg: *mut TrainingStatus) -> bool;
    fn warehouse_robot_interfaces__msg__TrainingStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<TrainingStatus>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__TrainingStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<TrainingStatus>);
    fn warehouse_robot_interfaces__msg__TrainingStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<TrainingStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<TrainingStatus>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__TrainingStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TrainingStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub experiment_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub experiment_name: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state_label: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub current_step: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub progress: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub score: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub result_path: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}

impl TrainingStatus {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_IDLE: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_PREPARING: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_RUNNING: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_EVALUATING: u8 = 3;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_PASSED: u8 = 4;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const STATE_FAILED: u8 = 5;

}


impl Default for TrainingStatus {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__TrainingStatus__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__TrainingStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for TrainingStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__TrainingStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__TrainingStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__TrainingStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for TrainingStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for TrainingStatus where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/TrainingStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__TrainingStatus() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__TransportFaultStatus() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__msg__TransportFaultStatus__init(msg: *mut TransportFaultStatus) -> bool;
    fn warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<TransportFaultStatus>, size: usize) -> bool;
    fn warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<TransportFaultStatus>);
    fn warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<TransportFaultStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<TransportFaultStatus>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__msg__TransportFaultStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TransportFaultStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub target: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub active: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub value: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub duration_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub remaining_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub seed: u64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub received_count: u64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub forwarded_count: u64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub dropped_count: u64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub duplicated_count: u64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}



impl Default for TransportFaultStatus {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__msg__TransportFaultStatus__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__msg__TransportFaultStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for TransportFaultStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__msg__TransportFaultStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for TransportFaultStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for TransportFaultStatus where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/msg/TransportFaultStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__msg__TransportFaultStatus() }
  }
}


