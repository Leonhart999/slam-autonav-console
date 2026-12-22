#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyTransportFault_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Request__init(msg: *mut ApplyTransportFault_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ApplyTransportFault_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ApplyTransportFault_Request>);
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ApplyTransportFault_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ApplyTransportFault_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ApplyTransportFault_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyTransportFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub target: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub value: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub duration_sec: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub seed: u64,

}



impl Default for ApplyTransportFault_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ApplyTransportFault_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ApplyTransportFault_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ApplyTransportFault_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyTransportFault_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ApplyTransportFault_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ApplyTransportFault_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ApplyTransportFault_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyTransportFault_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyTransportFault_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Response__init(msg: *mut ApplyTransportFault_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ApplyTransportFault_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ApplyTransportFault_Response>);
    fn warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ApplyTransportFault_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ApplyTransportFault_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ApplyTransportFault_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyTransportFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ApplyTransportFault_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ApplyTransportFault_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ApplyTransportFault_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ApplyTransportFault_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyTransportFault_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ApplyTransportFault_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ApplyTransportFault_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ApplyTransportFault_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyTransportFault_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyFault_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ApplyFault_Request__init(msg: *mut ApplyFault_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyFault_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ApplyFault_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyFault_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ApplyFault_Request>);
    fn warehouse_robot_interfaces__srv__ApplyFault_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ApplyFault_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ApplyFault_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ApplyFault_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub value: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub duration_sec: f64,

}



impl Default for ApplyFault_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ApplyFault_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ApplyFault_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ApplyFault_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyFault_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyFault_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyFault_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ApplyFault_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ApplyFault_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ApplyFault_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyFault_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyFault_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ApplyFault_Response__init(msg: *mut ApplyFault_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyFault_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ApplyFault_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ApplyFault_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ApplyFault_Response>);
    fn warehouse_robot_interfaces__srv__ApplyFault_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ApplyFault_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ApplyFault_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ApplyFault_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ApplyFault_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ApplyFault_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ApplyFault_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ApplyFault_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyFault_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyFault_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ApplyFault_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ApplyFault_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ApplyFault_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ApplyFault_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ApplyFault_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__CaptureConfiguration_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Request__init(msg: *mut CaptureConfiguration_Request) -> bool;
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<CaptureConfiguration_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<CaptureConfiguration_Request>);
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<CaptureConfiguration_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<CaptureConfiguration_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__CaptureConfiguration_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct CaptureConfiguration_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub reason: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub output_dir: rosidl_runtime_rs::String,

}



impl Default for CaptureConfiguration_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__CaptureConfiguration_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__CaptureConfiguration_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for CaptureConfiguration_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__CaptureConfiguration_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for CaptureConfiguration_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for CaptureConfiguration_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/CaptureConfiguration_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__CaptureConfiguration_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__CaptureConfiguration_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Response__init(msg: *mut CaptureConfiguration_Response) -> bool;
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<CaptureConfiguration_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<CaptureConfiguration_Response>);
    fn warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<CaptureConfiguration_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<CaptureConfiguration_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__CaptureConfiguration_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct CaptureConfiguration_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_path: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_checksum: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for CaptureConfiguration_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__CaptureConfiguration_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__CaptureConfiguration_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for CaptureConfiguration_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__CaptureConfiguration_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for CaptureConfiguration_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for CaptureConfiguration_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/CaptureConfiguration_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__CaptureConfiguration_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearTransportFault_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Request__init(msg: *mut ClearTransportFault_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ClearTransportFault_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ClearTransportFault_Request>);
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ClearTransportFault_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ClearTransportFault_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ClearTransportFault_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearTransportFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub structure_needs_at_least_one_member: u8,

}



impl Default for ClearTransportFault_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ClearTransportFault_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ClearTransportFault_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ClearTransportFault_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearTransportFault_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearTransportFault_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearTransportFault_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ClearTransportFault_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ClearTransportFault_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ClearTransportFault_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearTransportFault_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearTransportFault_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Response__init(msg: *mut ClearTransportFault_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ClearTransportFault_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ClearTransportFault_Response>);
    fn warehouse_robot_interfaces__srv__ClearTransportFault_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ClearTransportFault_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ClearTransportFault_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ClearTransportFault_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearTransportFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ClearTransportFault_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ClearTransportFault_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ClearTransportFault_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ClearTransportFault_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearTransportFault_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearTransportFault_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearTransportFault_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ClearTransportFault_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ClearTransportFault_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ClearTransportFault_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearTransportFault_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearFault_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ClearFault_Request__init(msg: *mut ClearFault_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ClearFault_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ClearFault_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ClearFault_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ClearFault_Request>);
    fn warehouse_robot_interfaces__srv__ClearFault_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ClearFault_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ClearFault_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ClearFault_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub structure_needs_at_least_one_member: u8,

}



impl Default for ClearFault_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ClearFault_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ClearFault_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ClearFault_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearFault_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearFault_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearFault_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ClearFault_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ClearFault_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ClearFault_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearFault_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearFault_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ClearFault_Response__init(msg: *mut ClearFault_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ClearFault_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ClearFault_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ClearFault_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ClearFault_Response>);
    fn warehouse_robot_interfaces__srv__ClearFault_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ClearFault_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ClearFault_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ClearFault_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ClearFault_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ClearFault_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ClearFault_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ClearFault_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearFault_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearFault_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ClearFault_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ClearFault_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ClearFault_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ClearFault_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ClearFault_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlMission_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ControlMission_Request__init(msg: *mut ControlMission_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ControlMission_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ControlMission_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ControlMission_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ControlMission_Request>);
    fn warehouse_robot_interfaces__srv__ControlMission_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ControlMission_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ControlMission_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ControlMission_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ControlMission_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub command: u8,

}

impl ControlMission_Request {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const PAUSE: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const RESUME: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const CANCEL: u8 = 3;

}


impl Default for ControlMission_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ControlMission_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ControlMission_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ControlMission_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlMission_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlMission_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlMission_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ControlMission_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ControlMission_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ControlMission_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlMission_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlMission_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ControlMission_Response__init(msg: *mut ControlMission_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ControlMission_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ControlMission_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ControlMission_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ControlMission_Response>);
    fn warehouse_robot_interfaces__srv__ControlMission_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ControlMission_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ControlMission_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ControlMission_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ControlMission_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ControlMission_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ControlMission_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ControlMission_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ControlMission_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlMission_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlMission_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlMission_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ControlMission_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ControlMission_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ControlMission_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlMission_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlTraining_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ControlTraining_Request__init(msg: *mut ControlTraining_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ControlTraining_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ControlTraining_Request>);
    fn warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ControlTraining_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ControlTraining_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ControlTraining_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ControlTraining_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub experiment_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub command: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub student_id: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub class_batch: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub evidence_json: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub output_dir: rosidl_runtime_rs::String,

}

impl ControlTraining_Request {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const START: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const COMPLETE_STEP: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const EVALUATE: u8 = 3;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const RESET: u8 = 4;

}


impl Default for ControlTraining_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ControlTraining_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ControlTraining_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ControlTraining_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlTraining_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ControlTraining_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ControlTraining_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ControlTraining_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlTraining_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlTraining_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ControlTraining_Response__init(msg: *mut ControlTraining_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ControlTraining_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ControlTraining_Response>);
    fn warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ControlTraining_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ControlTraining_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ControlTraining_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ControlTraining_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub score: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub result_path: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ControlTraining_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ControlTraining_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ControlTraining_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ControlTraining_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ControlTraining_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ControlTraining_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ControlTraining_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ControlTraining_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ControlTraining_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ExportReport_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ExportReport_Request__init(msg: *mut ExportReport_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ExportReport_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExportReport_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ExportReport_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExportReport_Request>);
    fn warehouse_robot_interfaces__srv__ExportReport_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExportReport_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ExportReport_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ExportReport_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExportReport_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub output_dir: rosidl_runtime_rs::String,

}



impl Default for ExportReport_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ExportReport_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ExportReport_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExportReport_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ExportReport_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ExportReport_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ExportReport_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExportReport_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExportReport_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ExportReport_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ExportReport_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ExportReport_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ExportReport_Response__init(msg: *mut ExportReport_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ExportReport_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ExportReport_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ExportReport_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ExportReport_Response>);
    fn warehouse_robot_interfaces__srv__ExportReport_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ExportReport_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ExportReport_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ExportReport_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExportReport_Response {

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



impl Default for ExportReport_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ExportReport_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ExportReport_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ExportReport_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ExportReport_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ExportReport_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ExportReport_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ExportReport_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ExportReport_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ExportReport_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ExportReport_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetHardware_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ResetHardware_Request__init(msg: *mut ResetHardware_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ResetHardware_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ResetHardware_Request>);
    fn warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ResetHardware_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ResetHardware_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ResetHardware_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetHardware_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub clear_health_history: bool,

}



impl Default for ResetHardware_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ResetHardware_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ResetHardware_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ResetHardware_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetHardware_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ResetHardware_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ResetHardware_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ResetHardware_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetHardware_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetHardware_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ResetHardware_Response__init(msg: *mut ResetHardware_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ResetHardware_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ResetHardware_Response>);
    fn warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ResetHardware_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ResetHardware_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ResetHardware_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetHardware_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ResetHardware_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ResetHardware_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ResetHardware_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ResetHardware_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetHardware_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ResetHardware_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ResetHardware_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ResetHardware_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetHardware_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetSafety_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ResetSafety_Request__init(msg: *mut ResetSafety_Request) -> bool;
    fn warehouse_robot_interfaces__srv__ResetSafety_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ResetSafety_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ResetSafety_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ResetSafety_Request>);
    fn warehouse_robot_interfaces__srv__ResetSafety_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ResetSafety_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<ResetSafety_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ResetSafety_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetSafety_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub structure_needs_at_least_one_member: u8,

}



impl Default for ResetSafety_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ResetSafety_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ResetSafety_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ResetSafety_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetSafety_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetSafety_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetSafety_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ResetSafety_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ResetSafety_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ResetSafety_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetSafety_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetSafety_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__ResetSafety_Response__init(msg: *mut ResetSafety_Response) -> bool;
    fn warehouse_robot_interfaces__srv__ResetSafety_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ResetSafety_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__ResetSafety_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ResetSafety_Response>);
    fn warehouse_robot_interfaces__srv__ResetSafety_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ResetSafety_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<ResetSafety_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__ResetSafety_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetSafety_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for ResetSafety_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__ResetSafety_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__ResetSafety_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ResetSafety_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetSafety_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetSafety_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__ResetSafety_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ResetSafety_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ResetSafety_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/ResetSafety_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__ResetSafety_Response() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__SetScenario_Request() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__SetScenario_Request__init(msg: *mut SetScenario_Request) -> bool;
    fn warehouse_robot_interfaces__srv__SetScenario_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<SetScenario_Request>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__SetScenario_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<SetScenario_Request>);
    fn warehouse_robot_interfaces__srv__SetScenario_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<SetScenario_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<SetScenario_Request>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__SetScenario_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SetScenario_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub scenario_name: rosidl_runtime_rs::String,

}



impl Default for SetScenario_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__SetScenario_Request__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__SetScenario_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for SetScenario_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__SetScenario_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__SetScenario_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__SetScenario_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for SetScenario_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for SetScenario_Request where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/SetScenario_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__SetScenario_Request() }
  }
}


#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__SetScenario_Response() -> *const std::ffi::c_void;
}

#[link(name = "warehouse_robot_interfaces__rosidl_generator_c")]
extern "C" {
    fn warehouse_robot_interfaces__srv__SetScenario_Response__init(msg: *mut SetScenario_Response) -> bool;
    fn warehouse_robot_interfaces__srv__SetScenario_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<SetScenario_Response>, size: usize) -> bool;
    fn warehouse_robot_interfaces__srv__SetScenario_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<SetScenario_Response>);
    fn warehouse_robot_interfaces__srv__SetScenario_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<SetScenario_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<SetScenario_Response>) -> bool;
}

// Corresponds to warehouse_robot_interfaces__srv__SetScenario_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SetScenario_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub active_scenario: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for SetScenario_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !warehouse_robot_interfaces__srv__SetScenario_Response__init(&mut msg as *mut _) {
        panic!("Call to warehouse_robot_interfaces__srv__SetScenario_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for SetScenario_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__SetScenario_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__SetScenario_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { warehouse_robot_interfaces__srv__SetScenario_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for SetScenario_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for SetScenario_Response where Self: Sized {
  const TYPE_NAME: &'static str = "warehouse_robot_interfaces/srv/SetScenario_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__warehouse_robot_interfaces__srv__SetScenario_Response() }
  }
}






#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ApplyTransportFault() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ApplyTransportFault
#[allow(missing_docs, non_camel_case_types)]
pub struct ApplyTransportFault;

impl rosidl_runtime_rs::Service for ApplyTransportFault {
    type Request = ApplyTransportFault_Request;
    type Response = ApplyTransportFault_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ApplyTransportFault() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ApplyFault() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ApplyFault
#[allow(missing_docs, non_camel_case_types)]
pub struct ApplyFault;

impl rosidl_runtime_rs::Service for ApplyFault {
    type Request = ApplyFault_Request;
    type Response = ApplyFault_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ApplyFault() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__CaptureConfiguration() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__CaptureConfiguration
#[allow(missing_docs, non_camel_case_types)]
pub struct CaptureConfiguration;

impl rosidl_runtime_rs::Service for CaptureConfiguration {
    type Request = CaptureConfiguration_Request;
    type Response = CaptureConfiguration_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__CaptureConfiguration() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ClearTransportFault() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ClearTransportFault
#[allow(missing_docs, non_camel_case_types)]
pub struct ClearTransportFault;

impl rosidl_runtime_rs::Service for ClearTransportFault {
    type Request = ClearTransportFault_Request;
    type Response = ClearTransportFault_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ClearTransportFault() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ClearFault() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ClearFault
#[allow(missing_docs, non_camel_case_types)]
pub struct ClearFault;

impl rosidl_runtime_rs::Service for ClearFault {
    type Request = ClearFault_Request;
    type Response = ClearFault_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ClearFault() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ControlMission() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ControlMission
#[allow(missing_docs, non_camel_case_types)]
pub struct ControlMission;

impl rosidl_runtime_rs::Service for ControlMission {
    type Request = ControlMission_Request;
    type Response = ControlMission_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ControlMission() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ControlTraining() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ControlTraining
#[allow(missing_docs, non_camel_case_types)]
pub struct ControlTraining;

impl rosidl_runtime_rs::Service for ControlTraining {
    type Request = ControlTraining_Request;
    type Response = ControlTraining_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ControlTraining() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ExportReport() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ExportReport
#[allow(missing_docs, non_camel_case_types)]
pub struct ExportReport;

impl rosidl_runtime_rs::Service for ExportReport {
    type Request = ExportReport_Request;
    type Response = ExportReport_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ExportReport() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ResetHardware() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ResetHardware
#[allow(missing_docs, non_camel_case_types)]
pub struct ResetHardware;

impl rosidl_runtime_rs::Service for ResetHardware {
    type Request = ResetHardware_Request;
    type Response = ResetHardware_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ResetHardware() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ResetSafety() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__ResetSafety
#[allow(missing_docs, non_camel_case_types)]
pub struct ResetSafety;

impl rosidl_runtime_rs::Service for ResetSafety {
    type Request = ResetSafety_Request;
    type Response = ResetSafety_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__ResetSafety() }
    }
}




#[link(name = "warehouse_robot_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__SetScenario() -> *const std::ffi::c_void;
}

// Corresponds to warehouse_robot_interfaces__srv__SetScenario
#[allow(missing_docs, non_camel_case_types)]
pub struct SetScenario;

impl rosidl_runtime_rs::Service for SetScenario {
    type Request = SetScenario_Request;
    type Response = SetScenario_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__warehouse_robot_interfaces__srv__SetScenario() }
    }
}


