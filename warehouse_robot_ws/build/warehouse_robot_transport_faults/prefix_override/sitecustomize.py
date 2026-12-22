import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/install/warehouse_robot_transport_faults'
