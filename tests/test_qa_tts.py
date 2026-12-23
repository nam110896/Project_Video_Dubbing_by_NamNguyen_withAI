"""QA 6: speech generation failures, with every engine and paid service faked."""
import numpy as np
import pytest
import soundfile as sf

from core.video_reader import Cancelled, Job
from qa_media import no_network, tone  # noqa: F401
from tts import voice_manager as vm
from tts.tts_cache import valid


def tasks_for(tmp_path, backend, count=3):
    return [(tmp_path / f"{i}.wav", f"Câu số {i}", dict(voice="v", backend=backend, rate=1, pitch=0))
            for i in range(count)]


def stats():
    return dict(cached=0, generated=0, failed=0, requests=0, retried=0)


def engine(behaviour, calls):
    class Fake:
        retries = 0

        def __init__(self, *args, **kwargs):
            pass

        def speak(self, text, opts, path):
            calls.append(text)
            behaviour(len(calls), path)

    return Fake


def good(n, path):
    tone(path, 0.2)


def silent(n, path):
    sf.write(str(path), np.zeros(4800, np.float32), 24000)


def truncated(n, path):
    path.write_bytes(b"RIFF\xff\xff\x00\x00WAVE")


def crash(n, path):
    path.write_bytes(b"partial")
    raise RuntimeError("engine crashed")


ENGINES = {"Piper": "Local", "Google": "Google", "Azure": "Azure"}


@pytest.mark.parametrize("backend", ENGINES)
@pytest.mark.parametrize("failure", [silent, truncated, crash])
def test_bad_audio_is_reported_and_never_cached(monkeypatch, tmp_path, backend, failure):
    calls = []
    monkeypatch.setattr(vm, ENGINES[backend], engine(failure, calls))
    with pytest.raises(ValueError, match=backend):
        vm.generate(tasks_for(tmp_path, backend), {}, Job(), stats(), 1000)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("backend", ENGINES)
def test_retry_after_a_failure_only_makes_the_missing_lines(monkeypatch, tmp_path, backend):
    calls = []

    tasks = tasks_for(tmp_path, backend)

    # Piper speaks lines in parallel, so choose the failing line by its text, not by call order.
    class FailsSecondLine(engine(good, calls)):
        def speak(self, text, opts, path):
            if text == tasks[1][1]:
                calls.append(text)
                crash(len(calls), path)
            super().speak(text, opts, path)

    monkeypatch.setattr(vm, ENGINES[backend], FailsSecondLine)
    with pytest.raises(ValueError):
        vm.generate(tasks, {}, Job(), stats(), 1000)
    assert valid(tasks[0][0])
    calls.clear()
    monkeypatch.setattr(vm, ENGINES[backend], engine(good, calls))
    result = stats()
    assert vm.generate(tasks, {}, Job(), result, 1000) == [p for p, _, _ in tasks]
    assert tasks[0][1] not in calls and all(valid(p) for p, _, _ in tasks)
    assert result["cached"] >= len(tasks[0][1])


def test_more_characters_than_confirmed_are_never_sent(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(vm, "Google", engine(good, calls))
    with pytest.raises(ValueError, match="xác nhận"):
        vm.generate(tasks_for(tmp_path, "Google"), {}, Job(), stats(), 3)
    assert calls == []


def test_cancel_stops_before_the_next_line(monkeypatch, tmp_path):
    job, calls = Job(), []

    def cancel_after_first(n, path):
        good(n, path)
        job.cancel()

    monkeypatch.setattr(vm, "Google", engine(cancel_after_first, calls))
    with pytest.raises(Cancelled):
        vm.generate(tasks_for(tmp_path, "Google"), {}, job, stats(), 1000)
    assert len(calls) == 1 and not list(tmp_path.glob("????????????????????????????????.wav"))
