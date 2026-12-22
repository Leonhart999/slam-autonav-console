#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to warehouse_robot_interfaces__msg__FaultState

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct FaultState {

    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub value: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub active: bool,

}



impl Default for FaultState {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::FaultState::default())
  }
}

impl rosidl_runtime_rs::Message for FaultState {
  type RmwMsg = super::msg::rmw::FaultState;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        fault_type: msg.fault_type.as_str().into(),
        value: msg.value,
        active: msg.active,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        fault_type: msg.fault_type.as_str().into(),
      value: msg.value,
      active: msg.active,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      fault_type: msg.fault_type.to_string(),
      value: msg.value,
      active: msg.active,
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__HardwareStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct HardwareStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mode: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub mode_label: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub profile_name: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub ready: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub capabilities: Vec<std::string::String>,


    // This member is not documented.
    #[allow(missing_docs)]
    pub missing_requirements: Vec<std::string::String>,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_code: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_message: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::Time,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::HardwareStatus::default())
  }
}

impl rosidl_runtime_rs::Message for HardwareStatus {
  type RmwMsg = super::msg::rmw::HardwareStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        mode: msg.mode,
        mode_label: msg.mode_label.as_str().into(),
        profile_name: msg.profile_name.as_str().into(),
        ready: msg.ready,
        capabilities: msg.capabilities
          .into_iter()
          .map(|elem| elem.as_str().into())
          .collect(),
        missing_requirements: msg.missing_requirements
          .into_iter()
          .map(|elem| elem.as_str().into())
          .collect(),
        error_code: msg.error_code.as_str().into(),
        error_message: msg.error_message.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      mode: msg.mode,
        mode_label: msg.mode_label.as_str().into(),
        profile_name: msg.profile_name.as_str().into(),
      ready: msg.ready,
        capabilities: msg.capabilities
          .iter()
          .map(|elem| elem.as_str().into())
          .collect(),
        missing_requirements: msg.missing_requirements
          .iter()
          .map(|elem| elem.as_str().into())
          .collect(),
        error_code: msg.error_code.as_str().into(),
        error_message: msg.error_message.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      mode: msg.mode,
      mode_label: msg.mode_label.to_string(),
      profile_name: msg.profile_name.to_string(),
      ready: msg.ready,
      capabilities: msg.capabilities
          .into_iter()
          .map(|elem| elem.to_string())
          .collect(),
      missing_requirements: msg.missing_requirements
          .into_iter()
          .map(|elem| elem.to_string())
          .collect(),
      error_code: msg.error_code.to_string(),
      error_message: msg.error_message.to_string(),
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__LocalizationStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    pub state_label: std::string::String,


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
    pub map_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_checksum: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::Time,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::LocalizationStatus::default())
  }
}

impl rosidl_runtime_rs::Message for LocalizationStatus {
  type RmwMsg = super::msg::rmw::LocalizationStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        localized: msg.localized,
        state: msg.state,
        state_label: msg.state_label.as_str().into(),
        position_variance: msg.position_variance,
        yaw_variance: msg.yaw_variance,
        data_age_sec: msg.data_age_sec,
        map_id: msg.map_id.as_str().into(),
        map_checksum: msg.map_checksum.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      localized: msg.localized,
      state: msg.state,
        state_label: msg.state_label.as_str().into(),
      position_variance: msg.position_variance,
      yaw_variance: msg.yaw_variance,
      data_age_sec: msg.data_age_sec,
        map_id: msg.map_id.as_str().into(),
        map_checksum: msg.map_checksum.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      localized: msg.localized,
      state: msg.state,
      state_label: msg.state_label.to_string(),
      position_variance: msg.position_variance,
      yaw_variance: msg.yaw_variance,
      data_age_sec: msg.data_age_sec,
      map_id: msg.map_id.to_string(),
      map_checksum: msg.map_checksum.to_string(),
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__ConfigurationSnapshot

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ConfigurationSnapshot {

    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub schema_version: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub software_version: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub git_commit: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub run_mode: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub profile_name: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_checksum: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_checksum: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub snapshot_path: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::Time,

}



impl Default for ConfigurationSnapshot {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ConfigurationSnapshot::default())
  }
}

impl rosidl_runtime_rs::Message for ConfigurationSnapshot {
  type RmwMsg = super::msg::rmw::ConfigurationSnapshot;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        snapshot_id: msg.snapshot_id.as_str().into(),
        schema_version: msg.schema_version.as_str().into(),
        software_version: msg.software_version.as_str().into(),
        git_commit: msg.git_commit.as_str().into(),
        run_mode: msg.run_mode.as_str().into(),
        profile_name: msg.profile_name.as_str().into(),
        map_id: msg.map_id.as_str().into(),
        map_checksum: msg.map_checksum.as_str().into(),
        configuration_checksum: msg.configuration_checksum.as_str().into(),
        snapshot_path: msg.snapshot_path.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        snapshot_id: msg.snapshot_id.as_str().into(),
        schema_version: msg.schema_version.as_str().into(),
        software_version: msg.software_version.as_str().into(),
        git_commit: msg.git_commit.as_str().into(),
        run_mode: msg.run_mode.as_str().into(),
        profile_name: msg.profile_name.as_str().into(),
        map_id: msg.map_id.as_str().into(),
        map_checksum: msg.map_checksum.as_str().into(),
        configuration_checksum: msg.configuration_checksum.as_str().into(),
        snapshot_path: msg.snapshot_path.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      snapshot_id: msg.snapshot_id.to_string(),
      schema_version: msg.schema_version.to_string(),
      software_version: msg.software_version.to_string(),
      git_commit: msg.git_commit.to_string(),
      run_mode: msg.run_mode.to_string(),
      profile_name: msg.profile_name.to_string(),
      map_id: msg.map_id.to_string(),
      map_checksum: msg.map_checksum.to_string(),
      configuration_checksum: msg.configuration_checksum.to_string(),
      snapshot_path: msg.snapshot_path.to_string(),
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__MissionMetrics

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct MissionMetrics {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub final_state: std::string::String,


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
    pub scenario_name: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub map_checksum: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub configuration_checksum: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub run_mode: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub hardware_profile: std::string::String,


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
    pub stamp: builtin_interfaces::msg::Time,

}



impl Default for MissionMetrics {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::MissionMetrics::default())
  }
}

impl rosidl_runtime_rs::Message for MissionMetrics {
  type RmwMsg = super::msg::rmw::MissionMetrics;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        mission_id: msg.mission_id.as_str().into(),
        final_state: msg.final_state.as_str().into(),
        error_code: msg.error_code,
        duration_sec: msg.duration_sec,
        distance_m: msg.distance_m,
        safety_event_count: msg.safety_event_count,
        retry_count: msg.retry_count,
        scenario_name: msg.scenario_name.as_str().into(),
        map_id: msg.map_id.as_str().into(),
        map_checksum: msg.map_checksum.as_str().into(),
        configuration_id: msg.configuration_id.as_str().into(),
        configuration_checksum: msg.configuration_checksum.as_str().into(),
        run_mode: msg.run_mode.as_str().into(),
        hardware_profile: msg.hardware_profile.as_str().into(),
        recovery_count: msg.recovery_count,
        fault_seed: msg.fault_seed,
        transport_dropped_count: msg.transport_dropped_count,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        mission_id: msg.mission_id.as_str().into(),
        final_state: msg.final_state.as_str().into(),
      error_code: msg.error_code,
      duration_sec: msg.duration_sec,
      distance_m: msg.distance_m,
      safety_event_count: msg.safety_event_count,
      retry_count: msg.retry_count,
        scenario_name: msg.scenario_name.as_str().into(),
        map_id: msg.map_id.as_str().into(),
        map_checksum: msg.map_checksum.as_str().into(),
        configuration_id: msg.configuration_id.as_str().into(),
        configuration_checksum: msg.configuration_checksum.as_str().into(),
        run_mode: msg.run_mode.as_str().into(),
        hardware_profile: msg.hardware_profile.as_str().into(),
      recovery_count: msg.recovery_count,
      fault_seed: msg.fault_seed,
      transport_dropped_count: msg.transport_dropped_count,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      mission_id: msg.mission_id.to_string(),
      final_state: msg.final_state.to_string(),
      error_code: msg.error_code,
      duration_sec: msg.duration_sec,
      distance_m: msg.distance_m,
      safety_event_count: msg.safety_event_count,
      retry_count: msg.retry_count,
      scenario_name: msg.scenario_name.to_string(),
      map_id: msg.map_id.to_string(),
      map_checksum: msg.map_checksum.to_string(),
      configuration_id: msg.configuration_id.to_string(),
      configuration_checksum: msg.configuration_checksum.to_string(),
      run_mode: msg.run_mode.to_string(),
      hardware_profile: msg.hardware_profile.to_string(),
      recovery_count: msg.recovery_count,
      fault_seed: msg.fault_seed,
      transport_dropped_count: msg.transport_dropped_count,
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__MissionStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct MissionStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state_label: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stage: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub progress: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_code: u16,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_message: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub retry_count: u16,


    // This member is not documented.
    #[allow(missing_docs)]
    pub current_pose: geometry_msgs::msg::Pose2D,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::Time,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::MissionStatus::default())
  }
}

impl rosidl_runtime_rs::Message for MissionStatus {
  type RmwMsg = super::msg::rmw::MissionStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        mission_id: msg.mission_id.as_str().into(),
        state: msg.state,
        state_label: msg.state_label.as_str().into(),
        stage: msg.stage.as_str().into(),
        progress: msg.progress,
        error_code: msg.error_code,
        error_message: msg.error_message.as_str().into(),
        retry_count: msg.retry_count,
        current_pose: geometry_msgs::msg::Pose2D::into_rmw_message(std::borrow::Cow::Owned(msg.current_pose)).into_owned(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        mission_id: msg.mission_id.as_str().into(),
      state: msg.state,
        state_label: msg.state_label.as_str().into(),
        stage: msg.stage.as_str().into(),
      progress: msg.progress,
      error_code: msg.error_code,
        error_message: msg.error_message.as_str().into(),
      retry_count: msg.retry_count,
        current_pose: geometry_msgs::msg::Pose2D::into_rmw_message(std::borrow::Cow::Borrowed(&msg.current_pose)).into_owned(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      mission_id: msg.mission_id.to_string(),
      state: msg.state,
      state_label: msg.state_label.to_string(),
      stage: msg.stage.to_string(),
      progress: msg.progress,
      error_code: msg.error_code,
      error_message: msg.error_message.to_string(),
      retry_count: msg.retry_count,
      current_pose: geometry_msgs::msg::Pose2D::from_rmw_message(msg.current_pose),
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__RecoveryStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RecoveryStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state_label: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub mission_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stage: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub strategy: std::string::String,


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
    pub reason: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::Time,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::RecoveryStatus::default())
  }
}

impl rosidl_runtime_rs::Message for RecoveryStatus {
  type RmwMsg = super::msg::rmw::RecoveryStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        state: msg.state,
        state_label: msg.state_label.as_str().into(),
        mission_id: msg.mission_id.as_str().into(),
        stage: msg.stage.as_str().into(),
        strategy: msg.strategy.as_str().into(),
        attempt: msg.attempt,
        maximum_attempts: msg.maximum_attempts,
        trigger_error_code: msg.trigger_error_code,
        reason: msg.reason.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      state: msg.state,
        state_label: msg.state_label.as_str().into(),
        mission_id: msg.mission_id.as_str().into(),
        stage: msg.stage.as_str().into(),
        strategy: msg.strategy.as_str().into(),
      attempt: msg.attempt,
      maximum_attempts: msg.maximum_attempts,
      trigger_error_code: msg.trigger_error_code,
        reason: msg.reason.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      state: msg.state,
      state_label: msg.state_label.to_string(),
      mission_id: msg.mission_id.to_string(),
      stage: msg.stage.to_string(),
      strategy: msg.strategy.to_string(),
      attempt: msg.attempt,
      maximum_attempts: msg.maximum_attempts,
      trigger_error_code: msg.trigger_error_code,
      reason: msg.reason.to_string(),
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__SafetyStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    pub reason: std::string::String,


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
    pub stamp: builtin_interfaces::msg::Time,

}



impl Default for SafetyStatus {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::SafetyStatus::default())
  }
}

impl rosidl_runtime_rs::Message for SafetyStatus {
  type RmwMsg = super::msg::rmw::SafetyStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        command_allowed: msg.command_allowed,
        latched: msg.latched,
        reason: msg.reason.as_str().into(),
        emergency_stop: msg.emergency_stop,
        bumper_pressed: msg.bumper_pressed,
        localization_required: msg.localization_required,
        scan_age_sec: msg.scan_age_sec,
        odom_age_sec: msg.odom_age_sec,
        battery_age_sec: msg.battery_age_sec,
        localization_age_sec: msg.localization_age_sec,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      command_allowed: msg.command_allowed,
      latched: msg.latched,
        reason: msg.reason.as_str().into(),
      emergency_stop: msg.emergency_stop,
      bumper_pressed: msg.bumper_pressed,
      localization_required: msg.localization_required,
      scan_age_sec: msg.scan_age_sec,
      odom_age_sec: msg.odom_age_sec,
      battery_age_sec: msg.battery_age_sec,
      localization_age_sec: msg.localization_age_sec,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      command_allowed: msg.command_allowed,
      latched: msg.latched,
      reason: msg.reason.to_string(),
      emergency_stop: msg.emergency_stop,
      bumper_pressed: msg.bumper_pressed,
      localization_required: msg.localization_required,
      scan_age_sec: msg.scan_age_sec,
      odom_age_sec: msg.odom_age_sec,
      battery_age_sec: msg.battery_age_sec,
      localization_age_sec: msg.localization_age_sec,
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__SystemMetrics

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SystemMetrics {

    // This member is not documented.
    #[allow(missing_docs)]
    pub node_name: std::string::String,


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
    pub stamp: builtin_interfaces::msg::Time,

}



impl Default for SystemMetrics {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::SystemMetrics::default())
  }
}

impl rosidl_runtime_rs::Message for SystemMetrics {
  type RmwMsg = super::msg::rmw::SystemMetrics;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        node_name: msg.node_name.as_str().into(),
        process_cpu_sec: msg.process_cpu_sec,
        resident_memory_mib: msg.resident_memory_mib,
        publish_frequency_hz: msg.publish_frequency_hz,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        node_name: msg.node_name.as_str().into(),
      process_cpu_sec: msg.process_cpu_sec,
      resident_memory_mib: msg.resident_memory_mib,
      publish_frequency_hz: msg.publish_frequency_hz,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      node_name: msg.node_name.to_string(),
      process_cpu_sec: msg.process_cpu_sec,
      resident_memory_mib: msg.resident_memory_mib,
      publish_frequency_hz: msg.publish_frequency_hz,
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__TrainingStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TrainingStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub experiment_id: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub experiment_name: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub state_label: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub current_step: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub progress: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub score: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub result_path: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub stamp: builtin_interfaces::msg::Time,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::TrainingStatus::default())
  }
}

impl rosidl_runtime_rs::Message for TrainingStatus {
  type RmwMsg = super::msg::rmw::TrainingStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        experiment_id: msg.experiment_id.as_str().into(),
        experiment_name: msg.experiment_name.as_str().into(),
        state: msg.state,
        state_label: msg.state_label.as_str().into(),
        current_step: msg.current_step.as_str().into(),
        progress: msg.progress,
        score: msg.score,
        result_path: msg.result_path.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        experiment_id: msg.experiment_id.as_str().into(),
        experiment_name: msg.experiment_name.as_str().into(),
      state: msg.state,
        state_label: msg.state_label.as_str().into(),
        current_step: msg.current_step.as_str().into(),
      progress: msg.progress,
      score: msg.score,
        result_path: msg.result_path.as_str().into(),
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      experiment_id: msg.experiment_id.to_string(),
      experiment_name: msg.experiment_name.to_string(),
      state: msg.state,
      state_label: msg.state_label.to_string(),
      current_step: msg.current_step.to_string(),
      progress: msg.progress,
      score: msg.score,
      result_path: msg.result_path.to_string(),
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


// Corresponds to warehouse_robot_interfaces__msg__TransportFaultStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TransportFaultStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub target: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fault_type: std::string::String,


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
    pub stamp: builtin_interfaces::msg::Time,

}



impl Default for TransportFaultStatus {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::TransportFaultStatus::default())
  }
}

impl rosidl_runtime_rs::Message for TransportFaultStatus {
  type RmwMsg = super::msg::rmw::TransportFaultStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        target: msg.target.as_str().into(),
        fault_type: msg.fault_type.as_str().into(),
        active: msg.active,
        value: msg.value,
        duration_sec: msg.duration_sec,
        remaining_sec: msg.remaining_sec,
        seed: msg.seed,
        received_count: msg.received_count,
        forwarded_count: msg.forwarded_count,
        dropped_count: msg.dropped_count,
        duplicated_count: msg.duplicated_count,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.stamp)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        target: msg.target.as_str().into(),
        fault_type: msg.fault_type.as_str().into(),
      active: msg.active,
      value: msg.value,
      duration_sec: msg.duration_sec,
      remaining_sec: msg.remaining_sec,
      seed: msg.seed,
      received_count: msg.received_count,
      forwarded_count: msg.forwarded_count,
      dropped_count: msg.dropped_count,
      duplicated_count: msg.duplicated_count,
        stamp: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.stamp)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      target: msg.target.to_string(),
      fault_type: msg.fault_type.to_string(),
      active: msg.active,
      value: msg.value,
      duration_sec: msg.duration_sec,
      remaining_sec: msg.remaining_sec,
      seed: msg.seed,
      received_count: msg.received_count,
      forwarded_count: msg.forwarded_count,
      dropped_count: msg.dropped_count,
      duplicated_count: msg.duplicated_count,
      stamp: builtin_interfaces::msg::Time::from_rmw_message(msg.stamp),
    }
  }
}


