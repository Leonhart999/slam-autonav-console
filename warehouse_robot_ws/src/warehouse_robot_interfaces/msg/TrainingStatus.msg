uint8 STATE_IDLE=0
uint8 STATE_PREPARING=1
uint8 STATE_RUNNING=2
uint8 STATE_EVALUATING=3
uint8 STATE_PASSED=4
uint8 STATE_FAILED=5

string experiment_id
string experiment_name
uint8 state
string state_label
string current_step
float32 progress
float32 score
string result_path
builtin_interfaces/Time stamp
