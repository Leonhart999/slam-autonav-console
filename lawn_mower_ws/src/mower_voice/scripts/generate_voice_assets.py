#!/usr/bin/env python3
"""Generate the bundled Mandarin WAV prompts with the local eSpeak NG data."""

import argparse
import ctypes
from pathlib import Path
import sys
import wave


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE_ROOT))

from mower_voice.events import EVENT_DEFINITIONS  # noqa: E402


AUDIO_OUTPUT_RETRIEVAL = 1
POS_CHARACTER = 1
CHARS_UTF8 = 1


class EspeakSynthesizer:
    """Small ctypes adapter used only to produce deterministic assets."""

    def __init__(self, voice='cmn'):
        self.library = ctypes.CDLL('libespeak-ng.so.1')
        self._configure_api()
        self.sample_rate = self.library.espeak_Initialize(
            AUDIO_OUTPUT_RETRIEVAL, 0, None, 0,
        )
        if self.sample_rate <= 0:
            raise RuntimeError('eSpeak NG initialization failed')
        result = self.library.espeak_SetVoiceByName(voice.encode('utf-8'))
        if result != 0:
            raise RuntimeError(f'eSpeak NG voice unavailable: {voice}')

    def _configure_api(self):
        callback_type = ctypes.CFUNCTYPE(
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_short),
            ctypes.c_int,
            ctypes.c_void_p,
        )
        self.callback_type = callback_type
        self.library.espeak_Initialize.argtypes = [
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_int,
        ]
        self.library.espeak_Initialize.restype = ctypes.c_int
        self.library.espeak_SetSynthCallback.argtypes = [callback_type]
        self.library.espeak_SetSynthCallback.restype = None
        self.library.espeak_SetVoiceByName.argtypes = [ctypes.c_char_p]
        self.library.espeak_SetVoiceByName.restype = ctypes.c_int
        self.library.espeak_Synth.argtypes = [
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_uint,
            ctypes.c_int,
            ctypes.c_uint,
            ctypes.c_uint,
            ctypes.POINTER(ctypes.c_uint),
            ctypes.c_void_p,
        ]
        self.library.espeak_Synth.restype = ctypes.c_int
        self.library.espeak_Synchronize.argtypes = []
        self.library.espeak_Synchronize.restype = ctypes.c_int

    def synthesize(self, text):
        chunks = []

        @self.callback_type
        def callback(samples, count, events):
            del events
            if samples and count > 0:
                chunks.append(ctypes.string_at(samples, count * 2))
            return 0

        self._callback = callback
        self.library.espeak_SetSynthCallback(callback)
        payload = text.encode('utf-8')
        result = self.library.espeak_Synth(
            payload,
            len(payload) + 1,
            0,
            POS_CHARACTER,
            0,
            CHARS_UTF8,
            None,
            None,
        )
        if result != 0:
            raise RuntimeError(f'eSpeak NG synthesis failed: {result}')
        result = self.library.espeak_Synchronize()
        if result != 0:
            raise RuntimeError(f'eSpeak NG synchronization failed: {result}')
        return b''.join(chunks)


def write_wave(path, sample_rate, pcm):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(pcm)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--output',
        type=Path,
        default=PACKAGE_ROOT / 'assets' / 'zh-CN',
    )
    parser.add_argument('--voice', default='cmn')
    args = parser.parse_args()

    synthesizer = EspeakSynthesizer(args.voice)
    for event_id, definition in EVENT_DEFINITIONS.items():
        text = definition[2]
        target = args.output / f'{event_id}.wav'
        write_wave(
            target,
            synthesizer.sample_rate,
            synthesizer.synthesize(text),
        )
        print(f'{event_id}: {text} -> {target}')


if __name__ == '__main__':
    main()
