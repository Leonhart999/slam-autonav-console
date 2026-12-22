"""ROS-independent map fingerprint and parking clearance checks."""
import hashlib
import json
import math


def map_signature(msg):
    origin = msg.info.origin
    metadata = [msg.header.frame_id, msg.info.resolution, msg.info.width, msg.info.height,
                origin.position.x, origin.position.y, origin.position.z,
                origin.orientation.x, origin.orientation.y,
                origin.orientation.z, origin.orientation.w]
    return hashlib.sha256(json.dumps(metadata).encode() + msg.data.tobytes()).hexdigest()


def yaw(q):
    values = (q.x, q.y, q.z, q.w)
    if not all(math.isfinite(v) for v in values) or abs(sum(v*v for v in values)-1) > 0.05:
        raise ValueError('朝向四元数无效。')
    return math.atan2(2*(q.w*q.z + q.x*q.y), 1-2*(q.y*q.y + q.z*q.z))


def map_xy(grid, x, y):
    angle = yaw(grid.info.origin.orientation)
    dx, dy = x-grid.info.origin.position.x, y-grid.info.origin.position.y
    return (math.cos(angle)*dx+math.sin(angle)*dy,
            -math.sin(angle)*dx+math.cos(angle)*dy)


def check_target(grid, x, y, clearance=0.10, *, label='停车点'):
    """Check a circumscribed disk including cell extent; Nav2 still checks the path."""
    x, y = map_xy(grid, x, y)
    res, width, height = grid.info.resolution, grid.info.width, grid.info.height
    if not (clearance <= x < width*res-clearance and clearance <= y < height*res-clearance):
        raise ValueError(f'{label}过于接近地图边缘或位于地图外。')
    for row in range(math.floor((y-clearance)/res), math.floor((y+clearance)/res)+1):
        for col in range(math.floor((x-clearance)/res), math.floor((x+clearance)/res)+1):
            # Distance to the occupied square, not just its center.
            dx = max(col*res-x, 0, x-(col+1)*res)
            dy = max(row*res-y, 0, y-(row+1)*res)
            if dx*dx+dy*dy <= clearance*clearance:
                value = getattr(grid, 'check_data', grid.data)[row*width+col]
                if value < 0 or value >= 65:
                    raise ValueError(f'{label}周围 {clearance * 100:g} cm 内有障碍或未知区域，请选择更开阔的位置。')
