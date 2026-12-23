"""Shared helpers for the QA suite: generated sample media and a network block.

Every clip and voice is synthesised by FFmpeg/NumPy at test time, so there is nothing
to license and no binary to commit. No test here may open a network connection.
"""
import socket

import numpy as np
import pytest
import soundfile as sf

from core.subtitle_processor import cue
from core.video_reader import Job, probe

SR = 24000


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("A test tried to use the network")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


def tone(path, seconds, rate=SR, level=0.3):
    t = np.arange(round(seconds * rate)) / rate
    sf.write(str(path), (level * np.sin(2 * np.pi * 440 * t)).astype("float32"), rate)
    return path


def rows(*spans):
    spans = spans or ((0.5, 1.5), (2.0, 3.0))
    return [dict(cue(a, b, f"Câu thứ {i} tiếng Việt", approved=True), id=i)
            for i, (a, b) in enumerate(spans, 1)]


def make_clip(path, seconds=4):
    Job().run(["-f", "lavfi", "-i", f"color=c=navy:s=160x90:r=10:d={seconds}",
               "-f", "lavfi", "-i", f"sine=frequency=220:duration={seconds}",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", path])
    return probe(path, Job())


def mix_options(**changes):
    return dict(mode=1, voice=1, original=0.2, music=0.8, dialog=0.1, low=0.85, high=1.2,
                normalize=True, fade=0.05, quality=0, **changes)
