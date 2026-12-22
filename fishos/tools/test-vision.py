#!/usr/bin/env python3
"""Production model/worker check against a synthetic Unix MJPEG endpoint; no robot."""
import argparse
import json
import os
from pathlib import Path
import socketserver
from http.server import BaseHTTPRequestHandler
import subprocess
import tempfile
import threading
import time
import numpy as np
import cv2

root = Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser();parser.add_argument('--image');parser.add_argument('--device',choices=['auto','cpu','gpu'],default='cpu');parser.add_argument('--expected-label');args=parser.parse_args()
image=cv2.imread(args.image) if args.image else np.full((480,640,3),114,dtype=np.uint8)
assert image is not None
jpeg=cv2.imencode('.jpg',image)[1].tobytes()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*_): pass
    def do_GET(self):
        assert self.path.startswith('/stream?ip=192.168.1.8')
        self.send_response(200);self.send_header('Content-Type','multipart/x-mixed-replace; boundary=frame');self.end_headers()
        try:
            for _ in range(300):
                self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'+jpeg+b'\r\n');self.wfile.flush();time.sleep(.05)
        except (BrokenPipeError,ConnectionResetError): pass
class Server(socketserver.ThreadingMixIn,socketserver.UnixStreamServer): daemon_threads=True
with tempfile.TemporaryDirectory(prefix='fanmao-vision-') as folder:
    server=Server(folder+'/camera.sock',Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    process=subprocess.Popen([os.sys.executable,str(root/'tools/vision-worker.py'),'--socket',folder+'/camera.sock','--ip','192.168.1.8','--manifest',str(root/'vendor/vision/manifest.json'),'--device',args.device],stdout=subprocess.PIPE,stderr=open(folder+'/stderr','w'),text=True)
    result=[]
    def read():
        for line in process.stdout:
            result.append(json.loads(line))
    threading.Thread(target=read,daemon=True).start()
    deadline=time.monotonic()+30
    try:
        while len([r for r in result if r['type']=='frame'])<8 and time.monotonic()<deadline and process.poll() is None: time.sleep(.1)
        frames=[r for r in result if r['type']=='frame']
        assert len(frames)>=8, (result,Path(folder+'/stderr').read_text())
        assert not [r for r in result if r['type']=='error'],result
        assert frames[-1]['width']==image.shape[1] and frames[-1]['height']==image.shape[0]
        assert frames[-1]['image'].startswith('data:image/jpeg;base64,')
        if args.device=='gpu': assert frames[-1]['device']=='GPU'
        if args.expected_label: assert any(d['label']==args.expected_label for r in frames for d in r['detections']),frames[-1]['detections']
        expected_model='YOLO26s' if frames[-1]['device']=='GPU' else 'YOLO26n'
        assert frames[-1]['model']==expected_model,frames[-1]
        print(json.dumps({'device':frames[-1]['device'],'model':frames[-1]['model'],'frames':len(frames),'meanLatencyMs':round(sum(r['latency'] for r in frames)/len(frames),1),'detections':frames[-1]['detections']},ensure_ascii=False))
    finally:
        process.terminate();process.wait(timeout=7);server.shutdown();server.server_close()
