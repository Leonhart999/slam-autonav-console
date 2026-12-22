#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};




// Corresponds to warehouse_robot_interfaces__srv__ApplyTransportFault_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyTransportFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub target: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: std::string::String,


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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ApplyTransportFault_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ApplyTransportFault_Request {
  type RmwMsg = super::srv::rmw::ApplyTransportFault_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        target: msg.target.as_str().into(),
        fault_type: msg.fault_type.as_str().into(),
        value: msg.value,
        duration_sec: msg.duration_sec,
        seed: msg.seed,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        target: msg.target.as_str().into(),
        fault_type: msg.fault_type.as_str().into(),
      value: msg.value,
      duration_sec: msg.duration_sec,
      seed: msg.seed,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      target: msg.target.to_string(),
      fault_type: msg.fault_type.to_string(),
      value: msg.value,
      duration_sec: msg.duration_sec,
      seed: msg.seed,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ApplyTransportFault_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyTransportFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ApplyTransportFault_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ApplyTransportFault_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ApplyTransportFault_Response {
  type RmwMsg = super::srv::rmw::ApplyTransportFault_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        accepted: msg.accepted,
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      accepted: msg.accepted,
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      accepted: msg.accepted,
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ApplyFault_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub value: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub duration_sec: f64,

}



impl Default for ApplyFault_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ApplyFault_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ApplyFault_Request {
  type RmwMsg = super::srv::rmw::ApplyFault_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        fault_type: msg.fault_type.as_str().into(),
        value: msg.value,
        duration_sec: msg.duration_sec,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        fault_type: msg.fault_type.as_str().into(),
      value: msg.value,
      duration_sec: msg.duration_sec,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      fault_type: msg.fault_type.to_string(),
      value: msg.value,
      duration_sec: msg.duration_sec,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ApplyFault_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ApplyFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ApplyFault_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ApplyFault_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ApplyFault_Response {
  type RmwMsg = super::srv::rmw::ApplyFault_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        accepted: msg.accepted,
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      accepted: msg.accepted,
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      accepted: msg.accepted,
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__CaptureConfiguration_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct CaptureConfiguration_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub reason: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub output_dir: std::string::String,

}



impl Default for CaptureConfiguration_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::CaptureConfiguration_Request::default())
  }
}

impl rosidl_runtime_rs::Message for CaptureConfiguration_Request {
  type RmwMsg = super::srv::rmw::CaptureConfiguration_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        reason: msg.reason.as_str().into(),
        output_dir: msg.output_dir.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        reason: msg.reason.as_str().into(),
        output_dir: msg.output_dir.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      reason: msg.reason.to_string(),
      output_dir: msg.output_dir.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__CaptureConfiguration_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct CaptureConfiguration_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_path: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_checksum: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for CaptureConfiguration_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::CaptureConfiguration_Response::default())
  }
}

impl rosidl_runtime_rs::Message for CaptureConfiguration_Response {
  type RmwMsg = super::srv::rmw::CaptureConfiguration_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        success: msg.success,
        snapshot_id: msg.snapshot_id.as_str().into(),
        snapshot_path: msg.snapshot_path.as_str().into(),
        configuration_checksum: msg.configuration_checksum.as_str().into(),
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      success: msg.success,
        snapshot_id: msg.snapshot_id.as_str().into(),
        snapshot_path: msg.snapshot_path.as_str().into(),
        configuration_checksum: msg.configuration_checksum.as_str().into(),
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      success: msg.success,
      snapshot_id: msg.snapshot_id.to_string(),
      snapshot_path: msg.snapshot_path.to_string(),
      configuration_checksum: msg.configuration_checksum.to_string(),
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ClearTransportFault_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearTransportFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub structure_needs_at_least_one_member: u8,

}



impl Default for ClearTransportFault_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ClearTransportFault_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ClearTransportFault_Request {
  type RmwMsg = super::srv::rmw::ClearTransportFault_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ClearTransportFault_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearTransportFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ClearTransportFault_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ClearTransportFault_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ClearTransportFault_Response {
  type RmwMsg = super::srv::rmw::ClearTransportFault_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        success: msg.success,
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      success: msg.success,
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      success: msg.success,
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ClearFault_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearFault_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub structure_needs_at_least_one_member: u8,

}



impl Default for ClearFault_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ClearFault_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ClearFault_Request {
  type RmwMsg = super::srv::rmw::ClearFault_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ClearFault_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ClearFault_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ClearFault_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ClearFault_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ClearFault_Response {
  type RmwMsg = super::srv::rmw::ClearFault_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        success: msg.success,
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      success: msg.success,
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      success: msg.success,
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ControlMission_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ControlMission_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: std::string::String,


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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ControlMission_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ControlMission_Request {
  type RmwMsg = super::srv::rmw::ControlMission_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        mission_id: msg.mission_id.as_str().into(),
        command: msg.command,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        mission_id: msg.mission_id.as_str().into(),
      command: msg.command,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      mission_id: msg.mission_id.to_string(),
      command: msg.command,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ControlMission_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    pub message: std::string::String,

}



impl Default for ControlMission_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ControlMission_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ControlMission_Response {
  type RmwMsg = super::srv::rmw::ControlMission_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        accepted: msg.accepted,
        state: msg.state,
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      accepted: msg.accepted,
      state: msg.state,
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      accepted: msg.accepted,
      state: msg.state,
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ControlTraining_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ControlTraining_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub experiment_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub command: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub student_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub class_batch: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub evidence_json: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub output_dir: std::string::String,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ControlTraining_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ControlTraining_Request {
  type RmwMsg = super::srv::rmw::ControlTraining_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        experiment_id: msg.experiment_id.as_str().into(),
        command: msg.command,
        student_id: msg.student_id.as_str().into(),
        class_batch: msg.class_batch.as_str().into(),
        evidence_json: msg.evidence_json.as_str().into(),
        output_dir: msg.output_dir.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        experiment_id: msg.experiment_id.as_str().into(),
      command: msg.command,
        student_id: msg.student_id.as_str().into(),
        class_batch: msg.class_batch.as_str().into(),
        evidence_json: msg.evidence_json.as_str().into(),
        output_dir: msg.output_dir.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      experiment_id: msg.experiment_id.to_string(),
      command: msg.command,
      student_id: msg.student_id.to_string(),
      class_batch: msg.class_batch.to_string(),
      evidence_json: msg.evidence_json.to_string(),
      output_dir: msg.output_dir.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ControlTraining_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    pub result_path: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ControlTraining_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ControlTraining_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ControlTraining_Response {
  type RmwMsg = super::srv::rmw::ControlTraining_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        accepted: msg.accepted,
        state: msg.state,
        score: msg.score,
        result_path: msg.result_path.as_str().into(),
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      accepted: msg.accepted,
      state: msg.state,
      score: msg.score,
        result_path: msg.result_path.as_str().into(),
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      accepted: msg.accepted,
      state: msg.state,
      score: msg.score,
      result_path: msg.result_path.to_string(),
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ExportReport_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExportReport_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub output_dir: std::string::String,

}



impl Default for ExportReport_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ExportReport_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ExportReport_Request {
  type RmwMsg = super::srv::rmw::ExportReport_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        output_dir: msg.output_dir.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        output_dir: msg.output_dir.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      output_dir: msg.output_dir.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ExportReport_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ExportReport_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub report_path: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ExportReport_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ExportReport_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ExportReport_Response {
  type RmwMsg = super::srv::rmw::ExportReport_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        success: msg.success,
        report_path: msg.report_path.as_str().into(),
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      success: msg.success,
        report_path: msg.report_path.as_str().into(),
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      success: msg.success,
      report_path: msg.report_path.to_string(),
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ResetHardware_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetHardware_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub clear_health_history: bool,

}



impl Default for ResetHardware_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ResetHardware_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ResetHardware_Request {
  type RmwMsg = super::srv::rmw::ResetHardware_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        clear_health_history: msg.clear_health_history,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      clear_health_history: msg.clear_health_history,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      clear_health_history: msg.clear_health_history,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ResetHardware_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetHardware_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ResetHardware_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ResetHardware_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ResetHardware_Response {
  type RmwMsg = super::srv::rmw::ResetHardware_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        success: msg.success,
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      success: msg.success,
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      success: msg.success,
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ResetSafety_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetSafety_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub structure_needs_at_least_one_member: u8,

}



impl Default for ResetSafety_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ResetSafety_Request::default())
  }
}

impl rosidl_runtime_rs::Message for ResetSafety_Request {
  type RmwMsg = super::srv::rmw::ResetSafety_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      structure_needs_at_least_one_member: msg.structure_needs_at_least_one_member,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__ResetSafety_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ResetSafety_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for ResetSafety_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::ResetSafety_Response::default())
  }
}

impl rosidl_runtime_rs::Message for ResetSafety_Response {
  type RmwMsg = super::srv::rmw::ResetSafety_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        success: msg.success,
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      success: msg.success,
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      success: msg.success,
      message: msg.message.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__SetScenario_Request

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SetScenario_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub scenario_name: std::string::String,

}



impl Default for SetScenario_Request {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::SetScenario_Request::default())
  }
}

impl rosidl_runtime_rs::Message for SetScenario_Request {
  type RmwMsg = super::srv::rmw::SetScenario_Request;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        scenario_name: msg.scenario_name.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        scenario_name: msg.scenario_name.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      scenario_name: msg.scenario_name.to_string(),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__srv__SetScenario_Response

// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SetScenario_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub active_scenario: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: std::string::String,

}



impl Default for SetScenario_Response {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::srv::rmw::SetScenario_Response::default())
  }
}

impl rosidl_runtime_rs::Message for SetScenario_Response {
  type RmwMsg = super::srv::rmw::SetScenario_Response;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        success: msg.success,
        active_scenario: msg.active_scenario.as_str().into(),
        message: msg.message.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      success: msg.success,
        active_scenario: msg.active_scenario.as_str().into(),
        message: msg.message.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      success: msg.success,
      active_scenario: msg.active_scenario.to_string(),
      message: msg.message.to_string(),
    }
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


