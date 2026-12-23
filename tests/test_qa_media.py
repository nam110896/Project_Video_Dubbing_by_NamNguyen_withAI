"""QA 7, 8, 10, 11, 12: sync, FFmpeg failures, cancellation, cleanup and output checks.

Integration tests: they run the real mixer and exporter on small generated clips.
"""
import shutil
import threading
import time

import numpy as np
import pytest
import soundfile as sf

from core import audio_sync, video_reader
from core.video_exporter import export
from core.video_reader import Cancelled, Job, probe
from qa_media import SR, make_clip, mix_options, no_network, rows, tone  # noqa: F401

pytestmark = pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")),
                                reason="FFmpeg and FFprobe are required")


@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    return make_clip(tmp_path_factory.mktemp("clip") / "Phim mẫu.mp4")


def voices(folder, *seconds):
    return [tone(folder / f"v{i}.wav", s) for i, s in enumerate(seconds)]


def loud(audio, a, b):
    return float(np.abs(audio[int(a * SR):int(b * SR)]).max())


def leftovers(folder):
    return sorted(p.name for p in folder.rglob("*") if p.name.startswith(".dub-") or ".tmp" in p.name)


# 7. synchronisation ---------------------------------------------------------
def test_each_line_starts_at_its_timestamp(tmp_path):
    out = tmp_path / "speech.wav"
    audio_sync.timeline(rows(), voices(tmp_path, 0.6, 0.6), 4, out, Job())
    audio, sr = sf.read(out)
    assert sr == SR and len(audio) == 4 * SR
    assert loud(audio, 0, 0.49) == 0 and loud(audio, 0.5, 0.6) > 0.1
    assert loud(audio, 1.2, 1.99) == 0 and loud(audio, 2.0, 2.1) > 0.1


def test_long_line_is_sped_up_to_fit_but_never_beyond_the_cap(tmp_path):
    long = tone(tmp_path / "long.wav", 1.2)
    assert len(audio_sync.fit(long, 1.0, 0.85, 1.35, Job())) <= SR
    assert len(audio_sync.fit(long, 0.5, 0.85, 9.0, Job())) == pytest.approx(1.2 / 1.35 * SR, rel=0.03)


def test_line_past_the_end_of_the_video_is_an_error_not_a_cut(tmp_path):
    with pytest.raises(ValueError, match="Dòng 1 vượt cuối video"):
        audio_sync.timeline(rows((3.5, 3.9)), voices(tmp_path, 1.0), 4, tmp_path / "o.wav", Job())


def test_overlapping_lines_are_mixed_not_overwritten(tmp_path):
    out = tmp_path / "speech.wav"
    audio_sync.timeline(rows((0.5, 1.5), (0.5, 1.5)), voices(tmp_path, 0.6, 0.6), 4, out, Job())
    audio, _ = sf.read(out)
    assert loud(audio, 0.5, 1.0) == pytest.approx(0.6, abs=0.02)  # two voices at 0.3 add up


# 8. FFmpeg failures ---------------------------------------------------------
def test_corrupt_input_gives_a_readable_error(tmp_path):
    (tmp_path / "bad.mp4").write_bytes(b"not a video" * 100)
    with pytest.raises(ValueError, match="ffprobe"):
        probe(tmp_path / "bad.mp4", Job())


def test_missing_ffmpeg_is_named(monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setattr(video_reader, "ROOT", tmp_path)  # Windows looks in ROOT/bin
    with pytest.raises(ValueError, match="Không tìm thấy ffmpeg"):
        Job().run(["-version"])


def test_failed_speed_change_leaves_no_partial_file(tmp_path):
    long = tone(tmp_path / "long.wav", 1.2)

    class Broken(Job):
        def run(self, args, *a, **k):
            args[-1].write_bytes(b"half")
            raise ValueError("Ổ đĩa đã đầy • ffmpeg")

    with pytest.raises(ValueError, match="đầy"):
        audio_sync.fit(long, 1.0, 0.85, 1.35, Broken())
    assert [p.name for p in tmp_path.iterdir()] == ["long.wav"]


def test_export_from_a_damaged_video_publishes_nothing(clip, tmp_path):
    damaged = tmp_path / "damaged.mp4"
    damaged.write_bytes(b"\0" * 2000)
    out = tmp_path / "out"
    out.mkdir()
    with pytest.raises(ValueError):
        export(dict(clip, path=str(damaged)), rows(), voices(tmp_path, 0.6, 0.6),
               mix_options(), out, "phim", Job())
    assert list(out.iterdir()) == []


# 10. cancellation -----------------------------------------------------------
def test_cancel_kills_a_running_ffmpeg_quickly():
    job = Job()
    threading.Timer(0.5, job.cancel).start()
    began = time.monotonic()
    with pytest.raises(Cancelled):
        job.run(["-re", "-f", "lavfi", "-i", "anullsrc", "-t", "60", "-f", "null", "-"])
    assert time.monotonic() - began < 10 and job.process is None


@pytest.mark.parametrize("when", [0.0, 0.5, 0.9])
def test_cancelled_export_publishes_nothing_and_cleans_up(clip, tmp_path, when):
    out = tmp_path / "out"
    out.mkdir()
    seen = []

    def report(fraction, stage):
        seen.append(fraction)
        if fraction >= when:
            job.cancel()

    job = Job(report)
    with pytest.raises(Cancelled):
        export(clip, rows(), voices(tmp_path, 0.6, 0.6), mix_options(), out, "phim", job)
    assert seen and list(out.iterdir()) == []


# 11 and 12. cleanup and output validation -----------------------------------
@pytest.mark.parametrize("extra", [{}, dict(quick_mp4=True, quick_original_pct=20)],
                         ids=["standard", "quick"])
def test_mp4_output_is_playable_complete_and_leaves_no_temporary_files(clip, tmp_path, extra):
    out = tmp_path / "out"
    out.mkdir()
    final = export(clip, rows(), voices(tmp_path, 0.6, 0.6), mix_options(**extra), out, "Tập 1", Job())
    result = probe(final, Job())
    assert (result["codec"], result["audio"]) == ("h264", "aac")
    assert result["duration"] == pytest.approx(clip["duration"], abs=0.3)
    assert "Câu thứ 2 tiếng Việt" in (final.parent / "Tập 1_transcript.txt").read_text("utf-8-sig")
    Job().run(["-i", final, "-f", "null", "-"])  # decodes from start to end
    assert leftovers(out) == []


def test_second_export_keeps_the_first(clip, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    first = export(clip, rows(), voices(tmp_path, 0.6, 0.6), mix_options(), out, "phim", Job())
    size = first.stat().st_size
    second = export(clip, rows(), voices(tmp_path, 0.6, 0.6), mix_options(), out, "phim", Job())
    assert first != second and first.stat().st_size == size


def test_audio_only_export_delivers_an_mp3_of_full_length(clip, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    folder = export(clip, rows(), voices(tmp_path, 0.6, 0.6), mix_options(), out, "phim", Job(), kind="mp3")
    [mp3] = folder.iterdir()  # the intermediate WAV stays in the staging folder
    assert mp3.suffix == ".mp3" and sf.info(str(mp3)).duration == pytest.approx(4, abs=0.2)
    assert leftovers(out) == []


@pytest.mark.parametrize("name", ["", "  ", "a/b", "tên?", "kết thúc bằng chấm."])
def test_unsafe_output_names_are_refused(clip, tmp_path, name):
    with pytest.raises(ValueError, match="Tên tệp"):
        export(clip, rows(), [], mix_options(), tmp_path, name, Job())
