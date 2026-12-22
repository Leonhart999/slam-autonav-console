uint8 STATE_UNINITIALIZED=0
uint8 STATE_INITIALIZING=1
uint8 STATE_LOCALIZED=2
uint8 STATE_STALE=3
uint8 STATE_UNCERTAIN=4

bool localized
uint8 state
string state_label
float64 position_variance
float64 yaw_variance
float64 data_age_sec
string map_id
string map_checksum
builtin_interfaces/Time stamp
