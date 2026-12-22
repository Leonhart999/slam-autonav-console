#!/usr/bin/env python3
"""Latest-frame local YOLO26 inference. Shares CameraHub's private socket stream."""
import argparse
import sys
import base64
import http.client
import json
import signal
import socket
import threading
import time
from urllib.parse import urlencode

from vision_model import create_session, detections, preprocess


def emit(data):
    print(json.dumps(data, ensure_ascii=False, allow_nan=False), flush=True)


def main():
    import cv2
    import numpy as np
    parser = argparse.ArgumentParser()
    parser.add_argument('--socket', required=True)
    parser.add_argument('--ip', required=True)
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--device', choices=['auto', 'cpu', 'gpu'], default='auto')
    args = parser.parse_args()
    session, device, model = create_session(args.manifest, args.device)
    stopped = threading.Event()
    lock = threading.Lock()
    latest = [None]
    connection = http.client.HTTPConnection('localhost', timeout=4)
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(4)
    sock.connect(args.socket)
    connection.sock = sock
    connection.request('GET', '/stream?' + urlencode({'ip': args.ip}))
    response = connection.getresponse()
    if response.status != 200:
        raise RuntimeError('摄像头共享服务不可用')
    def receive():
        try:
            buffer = b''
            sequence = 0
            while not stopped.is_set():
                chunk = response.read1(8192)
                if not chunk:
                    raise RuntimeError('摄像头视频已中断')
                buffer += chunk
                if len(buffer) > 1024*1024:
                    raise ValueError('摄像头帧过大')
                while True:
                    start = buffer.find(b'\xff\xd8')
                    if start < 0:
                        buffer = buffer[-1:]
                        break
                    buffer = buffer[start:]
                    end = buffer.find(b'\xff\xd9', 2)
                    if end < 0:
                        break
                    jpeg, buffer = buffer[:end+2], buffer[end+2:]
                    sequence += 1
                    with lock:
                        latest[0] = (sequence, jpeg, time.monotonic(), time.time()*1000)
        except Exception as exc:
            if not stopped.is_set():
                emit({'type':'error', 'message':str(exc)})
            stopped.set()
    def stop(*_):
        stopped.set()
        connection.close()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, stop)
    threading.Thread(target=receive, daemon=True).start()
    emit({'type':'ready', 'device':device, 'model':model})
    previous = 0
    try:
        while not stopped.is_set():
            tick = time.monotonic()
            with lock:
                frame = latest[0]
            if not frame or frame[0] == previous:
                stopped.wait(.02)
                continue
            previous, jpeg, received, at = frame
            if tick-received > .5:
                continue
            img = cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_COLOR)
            if img is None or img.shape[0]*img.shape[1] > 16000000:
                raise ValueError('图像解码失败')
            height, width = img.shape[:2]
            tensor, transform = preprocess(img)
            output = session.run(None, {session.get_inputs()[0].name:tensor})[0]
            boxes = detections(output, transform, width, height, .15)
            latency = (time.monotonic()-received)*1000
            if latency <= 1500:
                emit({'type':'frame', 'sequence':previous, 'image':'data:image/jpeg;base64,'+base64.b64encode(jpeg).decode(),
                      'width':width, 'height':height, 'receivedAt':at, 'latency':latency, 'detections':boxes, 'device':device, 'model':model})
            stopped.wait(max(0,.125-(time.monotonic()-tick)))
    finally:
        stop()


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        emit({'type':'error', 'message':str(exc)})
        raise SystemExit(1)
