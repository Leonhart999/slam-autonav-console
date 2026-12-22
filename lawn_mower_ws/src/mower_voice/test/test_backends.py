from pathlib import Path
import wave

import pytest

from mower_voice.backends import LogBackend, WavBackend, create_backend
from mower_voice.events import EVENT_DEFINITIONS, make_event


class Logger:
    def __init__(self):
        self.messages = []

    def info(self, message):
        self.messages.append(message)


class StopEvent:
    @staticmethod
    def is_set():
        return False


def test_log_backend_records_event():
    logger = Logger()
    backend = LogBackend(logger)

    result = backend.play(make_event('voice_test'), StopEvent())

    assert result.completed
    assert 'voice_test' in logger.messages[0]


def test_missing_assets_degrade_to_log(tmp_path):
    backend, error = create_backend(
        'wav', tmp_path, 'paplay', 0.8, Logger()
    )

    assert isinstance(backend, LogBackend)
    assert 'missing WAV assets' in error


def test_player_allowlist_rejects_shell_commands(tmp_path):
    with pytest.raises(ValueError):
        WavBackend(Path(tmp_path), 'sh', 0.8)


def test_release_assets_match_allowlist_and_pcm_format():
    assets = Path(__file__).parents[1] / 'assets' / 'zh-CN'
    files = {path.stem: path for path in assets.glob('*.wav')}

    assert set(files) == set(EVENT_DEFINITIONS)
    for path in files.values():
        with wave.open(str(path), 'rb') as audio:
            assert audio.getnchannels() == 1
            assert audio.getsampwidth() == 2
            assert audio.getframerate() == 22050
            assert 0.0 < audio.getnframes() / audio.getframerate() < 5.0
