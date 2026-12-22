
#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_Goal() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_Goal__init(msg: *mut ExecuteMission_Goal) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_Goal__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Goal>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_Goal__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Goal>);
    fn warehouse_robot_interfaces__action__ExecuteMission_Goal__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_Goal>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Goal>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_Goal
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_Goal {

    // This member is not documented.
    #[allow(missing_docs)]
    pub pickup: geometry_msgs::msg::rmw::Pose2D,


    // This member is not documented.
    #[allow(missing_docs)]
    pub dropoff: geometry_msgs::msg::rmw::Pose2D,


    // This member is not documented.
    #[allow(missing_docs)]
    pub charger: geometry_msgs::msg::rmw::Pose2D,

}



impl Default for ExecuteMission_Goal {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_Goal__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_Goal__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_Goal {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Goal__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Goal__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Goal__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_Goal {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_Goal where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_Goal";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_Goal() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_Result() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_Result__init(msg: *mut ExecuteMission_Result) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_Result__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Result>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_Result__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Result>);
    fn warehouse_robot_interfaces__action__ExecuteMission_Result__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_Result>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Result>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_Result
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_Result {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub final_state: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ExecuteMission_Result {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_Result__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_Result__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_Result {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Result__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Result__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Result__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_Result {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_Result where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_Result";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_Result() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_Feedback() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_Feedback__init(msg: *mut ExecuteMission_Feedback) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_Feedback__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Feedback>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_Feedback__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Feedback>);
    fn warehouse_robot_interfaces__action__ExecuteMission_Feedback__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_Feedback>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_Feedback>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_Feedback
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_Feedback {

    // This member is not documented.
    #[allow(missing_docs)]
    pub stage: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub progress: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub current_pose: geometry_msgs::msg::rmw::Pose2D,

}



impl Default for ExecuteMission_Feedback {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_Feedback__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_Feedback__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_Feedback {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Feedback__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Feedback__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_Feedback__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_Feedback {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_Feedback where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_Feedback";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_Feedback() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__init(msg: *mut ExecuteMission_FeedbackMessage) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_FeedbackMessage>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_FeedbackMessage>);
    fn warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_FeedbackMessage>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_FeedbackMessage>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_FeedbackMessage {

    // This member is not documented.
    #[allow(missing_docs)]
    pub goal_id: unique_identifier_msgs::msg::rmw::UUID,


    // This member is not documented.
    #[allow(missing_docs)]
    pub feedback: super::super::action::rmw::ExecuteMission_Feedback,

}



impl Default for ExecuteMission_FeedbackMessage {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_FeedbackMessage {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_FeedbackMessage {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_FeedbackMessage where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_FeedbackMessage";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_FeedbackMessage() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_Goal() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_Goal__init(msg: *mut RunScenario_Goal) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_Goal__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Goal>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_Goal__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Goal>);
    fn warehouse_robot_interfaces__action__RunScenario_Goal__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_Goal>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Goal>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_Goal
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_Goal {

    // This member is not documented.
    #[allow(missing_docs)]
    pub scenario_file: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub result_dir: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub repeats: u32,

}



impl Default for RunScenario_Goal {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_Goal__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_Goal__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_Goal {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Goal__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Goal__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Goal__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_Goal {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_Goal where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_Goal";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_Goal() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_Result() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_Result__init(msg: *mut RunScenario_Result) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_Result__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Result>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_Result__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Result>);
    fn warehouse_robot_interfaces__action__RunScenario_Result__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_Result>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Result>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_Result
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_Result {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub report_path: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for RunScenario_Result {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_Result__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_Result__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_Result {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Result__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Result__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Result__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_Result {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_Result where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_Result";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_Result() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_Feedback() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_Feedback__init(msg: *mut RunScenario_Feedback) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Feedback>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Feedback>);
    fn warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_Feedback>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_Feedback>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_Feedback
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_Feedback {

    // This member is not documented.
    #[allow(missing_docs)]
    pub stage: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub progress: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub iteration: u32,

}



impl Default for RunScenario_Feedback {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_Feedback__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_Feedback__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_Feedback {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_Feedback__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_Feedback {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_Feedback where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_Feedback";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_Feedback() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_FeedbackMessage() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__init(msg: *mut RunScenario_FeedbackMessage) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_FeedbackMessage>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_FeedbackMessage>);
    fn warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_FeedbackMessage>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_FeedbackMessage>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_FeedbackMessage
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_FeedbackMessage {

    // This member is not documented.
    #[allow(missing_docs)]
    pub goal_id: unique_identifier_msgs::msg::rmw::UUID,


    // This member is not documented.
    #[allow(missing_docs)]
    pub feedback: super::super::action::rmw::RunScenario_Feedback,

}



impl Default for RunScenario_FeedbackMessage {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_FeedbackMessage {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_FeedbackMessage__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_FeedbackMessage {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_FeedbackMessage where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_FeedbackMessage";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_FeedbackMessage() }
  }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__init(msg: *mut ExecuteMission_SendGoal_Request) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Request>);
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_SendGoal_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub goal_id: unique_identifier_msgs::msg::rmw::UUID,


    // This member is not documented.
    #[allow(missing_docs)]
    pub goal: super::super::action::rmw::ExecuteMission_Goal,

}



impl Default for ExecuteMission_SendGoal_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_SendGoal_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_SendGoal_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_SendGoal_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_SendGoal_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__init(msg: *mut ExecuteMission_SendGoal_Response) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Response>);
    fn warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_SendGoal_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_SendGoal_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}



impl Default for ExecuteMission_SendGoal_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_SendGoal_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_SendGoal_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_SendGoal_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_SendGoal_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_SendGoal_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__init(msg: *mut ExecuteMission_GetResult_Request) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Request>);
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_GetResult_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub goal_id: unique_identifier_msgs::msg::rmw::UUID,

}



impl Default for ExecuteMission_GetResult_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_GetResult_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_GetResult_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_GetResult_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_GetResult_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__init(msg: *mut ExecuteMission_GetResult_Response) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Response>);
    fn warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ExecuteMission_GetResult_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExecuteMission_GetResult_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub status: i8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub result: super::super::action::rmw::ExecuteMission_Result,

}



impl Default for ExecuteMission_GetResult_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExecuteMission_GetResult_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExecuteMission_GetResult_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExecuteMission_GetResult_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/ExecuteMission_GetResult_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_GetResult_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_SendGoal_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__init(msg: *mut RunScenario_SendGoal_Request) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Request>);
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_SendGoal_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_SendGoal_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub goal_id: unique_identifier_msgs::msg::rmw::UUID,


    // This member is not documented.
    #[allow(missing_docs)]
    pub goal: super::super::action::rmw::RunScenario_Goal,

}



impl Default for RunScenario_SendGoal_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_SendGoal_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_SendGoal_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_SendGoal_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_SendGoal_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_SendGoal_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_SendGoal_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_SendGoal_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__init(msg: *mut RunScenario_SendGoal_Response) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Response>);
    fn warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_SendGoal_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_SendGoal_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_SendGoal_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::rmw::Time,

}



impl Default for RunScenario_SendGoal_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_SendGoal_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_SendGoal_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_SendGoal_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_SendGoal_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_SendGoal_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_SendGoal_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_GetResult_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Request__init(msg: *mut RunScenario_GetResult_Request) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_GetResult_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_GetResult_Request>);
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_GetResult_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_GetResult_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_GetResult_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_GetResult_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub goal_id: unique_identifier_msgs::msg::rmw::UUID,

}



impl Default for RunScenario_GetResult_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_GetResult_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_GetResult_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_GetResult_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_GetResult_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_GetResult_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_GetResult_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_GetResult_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_GetResult_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_GetResult_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Response__init(msg: *mut RunScenario_GetResult_Response) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_GetResult_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RunScenario_GetResult_Response>);
    fn warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RunScenario_GetResult_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<RunScenario_GetResult_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_GetResult_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RunScenario_GetResult_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub status: i8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub result: super::super::action::rmw::RunScenario_Result,

}



impl Default for RunScenario_GetResult_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__action__RunScenario_GetResult_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__action__RunScenario_GetResult_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RunScenario_GetResult_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__action__RunScenario_GetResult_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RunScenario_GetResult_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RunScenario_GetResult_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/action/RunScenario_GetResult_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__action__RunScenario_GetResult_Response() }
  }
}






#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_SendGoal() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_SendGoal
#[allow(missing_docs, non_camel_case_types)]
pub struct ExecuteMission_SendGoal;

impl rosidl_runtime_rs::Service for ExecuteMission_SendGoal {
    type Request = ExecuteMission_SendGoal_Request;
    type Response = ExecuteMission_SendGoal_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_SendGoal() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_GetResult() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__action__ExecuteMission_GetResult
#[allow(missing_docs, non_camel_case_types)]
pub struct ExecuteMission_GetResult;

impl rosidl_runtime_rs::Service for ExecuteMission_GetResult {
    type Request = ExecuteMission_GetResult_Request;
    type Response = ExecuteMission_GetResult_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__ExecuteMission_GetResult() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__RunScenario_SendGoal() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_SendGoal
#[allow(missing_docs, non_camel_case_types)]
pub struct RunScenario_SendGoal;

impl rosidl_runtime_rs::Service for RunScenario_SendGoal {
    type Request = RunScenario_SendGoal_Request;
    type Response = RunScenario_SendGoal_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__RunScenario_SendGoal() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__RunScenario_GetResult() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__action__RunScenario_GetResult
#[allow(missing_docs, non_camel_case_types)]
pub struct RunScenario_GetResult;

impl rosidl_runtime_rs::Service for RunScenario_GetResult {
    type Request = RunScenario_GetResult_Request;
    type Response = RunScenario_GetResult_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__action__RunScenario_GetResult() }
    }
}


