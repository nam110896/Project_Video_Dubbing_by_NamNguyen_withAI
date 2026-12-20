from core.video_reader import probe
from core.video_reader import Reader, Job, Cancelled
from core.ocr_engine import OCR
from core.subtitle_detector import scan
from core.subtitle_manager import srt, read_srt
import pytest


def test_burned(rows, work):
    print(rows)
    assert len(rows) == 2
    assert "Việt Nam" in rows[0]["text"]
    srt(work / "test.srt", rows)
    assert read_srt(work / "test.srt")[0]["text"] == rows[0]["text"]


def test_other(clip):
    with Reader(clip) as r:
        txt = OCR("Tesseract").read(r.frame(2), (0, 0.75, 1, 1))[0]
        assert "Việt" in txt


def test_cancel_resume(clip, work):
    j = Job(lambda f, msg: j.cancel() if f > 0.25 else None)
    args = clip, (0, 0.75, 1, 1), "PaddleOCR", 2, 0.8
    with pytest.raises(Cancelled):
        scan(*args, j, folder=work)
    assert len(scan(*args, Job(), True, work)) == 2


def test_automatic_region(clip):
    from core.subtitle_detector import region

    roi, _ = region(clip, Job())
    assert roi[1] < 0.83 < roi[3]


def test_separate_repeat(clip, work):
    j = Job()
    p = work / "Repeated.mp4"
    j.run(
        [
            "-i",
            clip["path"],
            "-vf",
            "select='lt(t,4.5)',setpts=PTS-STARTPTS",
            "-an",
            "-c:v",
            "libx264",
            p,
        ]
    )
    final = work / "twice.mp4"
    j.run(["-stream_loop", 1, "-i", p, "-c", "copy", final])
    twice = scan(probe(final, j), (0, 0.75, 1, 1), "PaddleOCR", 5, 0.8, j, folder=work)
    assert len(twice) == 2 and twice[0]["text"] == twice[1]["text"]
    assert twice[1]["start"] > twice[0]["end"]


def test_viet_hd(clip, work):
    rows = scan(clip, (0, 0.75, 1, 1), "Việt HD", 2, 0.8, Job(), folder=work)
    assert len(rows) == 2
    assert "Việt Nam" in rows[0]["text"]
    assert "Hẹn gặp lại" in rows[1]["text"]
