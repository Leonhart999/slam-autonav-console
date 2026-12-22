"""Non-blocking-friendly local voice playback backends."""

from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
import threading

from .events import EVENT_DEFINITIONS


ALLOWED_PLAYERS = {'paplay', 'aplay'}


@dataclass(frozen=True)
class PlaybackResult:
    completed: bool
    interrupted: bool = False
    error: str = ''


class LogBackend:
    name = 'log'
    degraded = False
    last_error = ''

    def __init__(self, logger=None):
        self.logger = logger

    def play(self, event, stop_event):
        if stop_event.is_set():
            return PlaybackResult(False, interrupted=True)
        if self.logger is not None:
            self.logger.info(
                f'VOICE[{event.priority}] {event.event_id}: {event.text}'
            )
        return PlaybackResult(True)

    def stop(self):
        return None

    def set_volume(self, volume):
        del volume


class WavBackend:
    name = 'wav'

    def __init__(self, asset_directory, player='paplay', volume=0.8):
        if player not in ALLOWED_PLAYERS:
            raise ValueError(f'unsupported audio player: {player}')
        self.asset_directory = Path(asset_directory)
        self.player = player
        self.player_path = shutil.which(player)
        self.volume = float(volume)
        self._process = None
        self._lock = threading.Lock()
        missing = [
            event_id
            for event_id in EVENT_DEFINITIONS
            if not self._asset_path(event_id).is_file()
        ]
        errors = []
        if self.player_path is None:
            errors.append(f'audio player not found: {player}')
        if missing:
            errors.append(f'missing WAV assets: {", ".join(missing)}')
        self.last_error = '; '.join(errors)
        self.degraded = bool(errors)

    def _asset_path(self, event_id):
        return self.asset_directory / f'{event_id}.wav'

    def _command(self, path):
        if self.player == 'paplay':
            pulse_volume = round(
                max(0.0, min(1.0, self.volume)) * 65536
            )
            return [
                self.player_path,
                f'--volume={pulse_volume}',
                str(path),
            ]
        return [self.player_path, '-q', str(path)]

    def play(self, event, stop_event):
        if self.degraded:
            return PlaybackResult(False, error=self.last_error)
        path = self._asset_path(event.event_id)
        try:
            process = subprocess.Popen(
                self._command(path),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
        except OSError as error:
            return PlaybackResult(False, error=str(error))
        with self._lock:
            self._process = process
        try:
            while process.poll() is None:
                if stop_event.wait(0.02):
                    process.terminate()
                    try:
                        process.wait(timeout=1.0)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=1.0)
                    return PlaybackResult(False, interrupted=True)
            if process.returncode != 0:
                error = (process.stderr.read() or '').strip()
                return PlaybackResult(
                    False,
                    error=(
                        error
                        or f'{self.player} exited {process.returncode}'
                    ),
                )
            return PlaybackResult(True)
        finally:
            with self._lock:
                if self._process is process:
                    self._process = None

    def stop(self):
        with self._lock:
            process = self._process
        if process is not None and process.poll() is None:
            process.terminate()

    def set_volume(self, volume):
        self.volume = float(volume)


def create_backend(name, asset_directory, player, volume, logger=None):
    """Create the requested backend and explicitly degrade to Log."""

    if name == 'log':
        return LogBackend(logger), ''
    if name != 'wav':
        raise ValueError(f'unsupported voice backend: {name}')
    backend = WavBackend(asset_directory, player, volume)
    if backend.degraded:
        return LogBackend(logger), backend.last_error
    return backend, ''
