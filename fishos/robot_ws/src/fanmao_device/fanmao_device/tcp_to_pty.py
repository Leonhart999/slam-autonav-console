#!/usr/bin/env python3
"""Bridge FishBot's TCP client to a local raw PTY for the serial lidar driver."""
import argparse
import math
import os
from pathlib import Path
import pty
import select
import signal
import socket
import tty
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='0.0.0.0')
    parser.add_argument('--port', type=int, default=8889)
    parser.add_argument('--device', required=True)
    parser.add_argument('--peer-ip', default='', help='Optional expected lidar peer IPv4')
    parser.add_argument('--idle-timeout', type=float, default=5.0,
                        help='Reconnect after this many seconds without lidar bytes (default: 5)')
    args = parser.parse_args()
    if not math.isfinite(args.idle_timeout) or args.idle_timeout <= 0:
        parser.error('--idle-timeout must be a finite positive number')
    link = Path(args.device)
    if link.is_symlink() and not link.exists():
        old_target = Path(os.readlink(link))
        # Abrupt exits/reboots leave the link after the kernel removes its PTY.
        # Only reclaim the absolute PTY links created by this bridge.
        if old_target.parent == Path('/dev/pts') and old_target.name.isdecimal():
            link.unlink()
            print(f'Removed abandoned PTY link: {link} -> {old_target}', flush=True)
    if link.exists() or link.is_symlink():
        parser.error(f'{link} already exists; check the old bridge before removing it')
    link.parent.mkdir(parents=True, exist_ok=True)
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((args.host, args.port))
    server.listen(1)
    master, slave = pty.openpty()
    tty.setraw(slave)
    os.set_blocking(master, False)
    target = os.ttyname(slave)
    os.symlink(target, link)
    signal.signal(signal.SIGTERM, lambda *_: exit(0))
    print(f'Listening TCP {args.host}:{args.port} -> {link} ({target})', flush=True)
    try:
        while True:
            conn, peer = server.accept()
            if args.peer_ip and peer[0] != args.peer_ip:
                print(f'Rejected unexpected lidar peer: {peer[0]}', flush=True)
                conn.close()
                continue
            print(f'Connected: {peer[0]}:{peer[1]}', flush=True)
            tty.setraw(slave)
            conn.setblocking(False)
            to_pty, to_net = bytearray(), bytearray()
            last_received = time.monotonic()
            try:
                with conn:
                    while True:
                        remaining = args.idle_timeout - (time.monotonic() - last_received)
                        if remaining <= 0:
                            print(f'No lidar data for {args.idle_timeout:g}s; closing stale connection',
                                  flush=True)
                            break
                        reads = ([conn] if len(to_pty) < 262144 else [])
                        reads += [master] if len(to_net) < 262144 else []
                        writes = ([master] if to_pty else []) + ([conn] if to_net else [])
                        readable, writable, _ = select.select(reads, writes, [], min(1.0, remaining))
                        if conn in readable:
                            data = conn.recv(16384)
                            if not data:
                                break
                            last_received = time.monotonic()
                            to_pty.extend(data)
                        if master in readable:
                            to_net.extend(os.read(master, 16384))
                        if master in writable:
                            del to_pty[:os.write(master, to_pty)]
                        if conn in writable:
                            del to_net[:conn.send(to_net)]
            except (ConnectionError, BrokenPipeError) as exc:
                print(f'Connection ended: {exc}', flush=True)
            print('Waiting for reconnection', flush=True)
    finally:
        server.close()
        if link.is_symlink() and os.readlink(link) == target:
            link.unlink()
        os.close(master)
        os.close(slave)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
