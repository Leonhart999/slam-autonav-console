"""ROS camera service with a shared MJPEG source and a local preview socket."""
from pathlib import Path
import os
import json
import time
import signal
import tempfile
import threading
import uuid

from fanmao_bringup.paths import camera_socket
from fanmao_camera.hub import CameraHub
from fanmao_camera.server import CameraServer


def main():
    import rclpy
    from rclpy.node import Node
    from rclpy.signals import SignalHandlerOptions
    from fanmao_interfaces.srv import CapturePhoto
    from sensor_msgs.msg import CompressedImage
    from rclpy.duration import Duration
    from rclpy.qos import qos_profile_sensor_data
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = Node('fanmao_camera')
    hub = CameraHub()
    server = CameraServer(camera_socket(), hub)
    stopped = threading.Event()
    publisher = node.create_publisher(CompressedImage, '/fanmao/camera/image/compressed', qos_profile_sensor_data)
    last_sequence = 0

    def publish_frame():
        nonlocal last_sequence
        with hub.condition:
            sequence, jpeg, at = hub.sequence, hub.jpeg, hub.at
        age = time.monotonic() - at
        if jpeg and sequence != last_sequence and 0 <= age < 1.:
            message = CompressedImage()
            message.header.stamp = (node.get_clock().now() - Duration(seconds=age)).to_msg()
            message.header.frame_id = 'camera_frame'
            message.format, message.data = 'jpeg', jpeg
            publisher.publish(message)
            last_sequence = sequence

    node.create_timer(.1, publish_frame)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stopped.set())

    def capture(request, response):
        try:
            jpeg = hub.capture(request.camera_ip)
            folder = Path(os.environ.get('FANMAO_DATA_DIR', str(Path.home()/'.local/share/fanmao'))) / 'captures'
            folder.mkdir(parents=True, exist_ok=True, mode=0o700)
            target = folder / f'{uuid.uuid4().hex}.jpg'
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as output:
                temporary = Path(output.name)
                try:
                    output.write(jpeg); output.flush(); os.fsync(output.fileno())
                    os.replace(temporary, target)
                finally:
                    temporary.unlink(missing_ok=True)
            metadata = dict(taskId=request.task_id, stationId=request.station_id,
                            capturedAt=time.time()*1000, path=str(target))
            with target.with_suffix('.json').open('x') as output:
                os.chmod(output.name, 0o600)
                json.dump(metadata, output, ensure_ascii=False)
            response.success, response.path = True, str(target)
            response.message = '已保存新图像'
        except Exception as exc:
            response.success, response.message = False, str(exc)
        return response

    node.create_service(CapturePhoto, '/fanmao/camera/capture', capture)
    try:
        while rclpy.ok() and not stopped.is_set():
            rclpy.spin_once(node, timeout_sec=.1)
    finally:
        server.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
