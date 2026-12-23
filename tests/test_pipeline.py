import numpy as np, pytest, soundfile as sf

from core import audio_sync, performance18, pool, subtitle_manager
from core.video_exporter import bytes_per_second
from core.video_reader import Job, Cancelled
from tts.tts_cache import spoken


def wav(path, seconds, level=0.3):
    sf.write(path, np.full(int(24000 * seconds), level, dtype="float32"), 24000)
    return path


def test_silent_speech_is_rejected_only_when_there_are_words(tmp_path):
    silent = wav(tmp_path / "silent.wav", 1, 0)
    assert not spoken(silent, "Xin chào")
    assert spoken(silent, "...")
    assert spoken(wav(tmp_path / "voice.wav", 1), "Xin chào")


def timeline(tmp_path, rows, seconds):
    job = Job()
    paths = [wav(tmp_path / f"{i}.wav", s) for i, s in enumerate(seconds)]
    audio_sync.timeline(rows, paths, 10, tmp_path / "out.wav", job, high=1.0)
    return getattr(job, "timing_notice", "")


def test_overrun_is_reported_without_moving_lines(tmp_path):
    rows = [dict(start=1, end=2), dict(start=2.5, end=4)]
    assert "dòng 1" in timeline(tmp_path, rows, [2.5, 1])
    audio = sf.read(tmp_path / "out.wav")[0]
    assert audio[int(2.7 * 24000)] == pytest.approx(0.6, abs=0.01)


def test_fitting_and_intended_overlap_stay_quiet(tmp_path):
    assert timeline(tmp_path, [dict(start=1, end=2), dict(start=2.5, end=4)], [1.2, 1]) == ""
    assert timeline(tmp_path, [dict(start=1, end=3), dict(start=2, end=4)], [2, 1]) == ""


def test_disk_estimate_covers_intermediates():
    opt = dict(mode=1, original=0.3, dialog=0.1, music=0.8, normalize=True)
    assert bytes_per_second(opt, "mp3") >= 978007 - 176400
    assert bytes_per_second(opt, "mp4") >= 801605 - 176400
    assert bytes_per_second(dict(opt, mode=4), "mp4") >= 1000000


def test_failed_write_leaves_no_temp_file(tmp_path):
    with pytest.raises(UnicodeError):
        subtitle_manager.atomic(tmp_path / "a.txt", "\ud800")
    assert list(tmp_path.iterdir()) == []


def test_parallel_fit_gives_the_same_audio(tmp_path, monkeypatch):
    rows = [dict(start=4 * i, end=4 * i + 2) for i in range(5)]
    mixed = []
    for count in (1, 3):
        folder = tmp_path / str(count)
        folder.mkdir()
        paths = [wav(folder / f"{i}.wav", 2.2 + i / 10) for i in range(5)]
        monkeypatch.setattr(pool, "workers", lambda count=count: count)
        seen = []
        job = Job(lambda f, *a: seen.append(f))
        audio_sync.timeline(rows, paths, 20, folder / "out.wav", job)
        assert seen == sorted(seen)
        mixed.append(sf.read(folder / "out.wav")[0])
    assert np.array_equal(*mixed)


def test_pool_is_bounded_and_stops_on_cancel():
    job, started = Job(), []

    def work(child, item):
        started.append(item)
        child.check()

    with pytest.raises(Cancelled):
        pool.run(job, range(20), work, 2, lambda *a: job.cancel())
    assert len(started) <= 3


@pytest.mark.parametrize("choice,resolved,expected", [
    ("Auto Optimize", "Low Memory", 2), ("Low Memory", "Low Memory", 1),
    ("Auto Optimize", "Balanced", 4), ("Custom", "Custom", 3)])
def test_worker_count_respects_the_machine(monkeypatch, choice, resolved, expected):
    monkeypatch.setattr(pool.os, "cpu_count", lambda: 4)
    monkeypatch.setattr(performance18, "load", lambda: (choice, 3))
    monkeypatch.setattr(performance18, "current", lambda: dict(mode=resolved))
    assert pool.workers() == expected
