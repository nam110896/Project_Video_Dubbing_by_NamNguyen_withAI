from core.context_review import review, parse_names, polish
from core.video_reader import Job
from core.subtitle_processor import cue
import pytest


def test_vietnamese():
    assert polish("có lê mình sẽ đi...") == "Có lẽ mình sẽ đi..."
    assert polish("Tôi mua một quả lê") == "Tôi mua một quả lê"
    assert polish("“Đây là...phòng y tê?") == "Đây là... phòng y tế?"
    assert polish("Emsxin lỗi!") == "Em xin lỗi!"
    assert polish("Cơ thể mệt mỏi") == "Cơ thể mệt mỏi"
    assert polish("Mẹ có thể đi được không?") == "Mẹ có thể đi được không?"


def test_names():
    n = parse_names("Hơnge = Hanae\nAki = Aiko")
    assert polish("Hơnge, Aki và Akira", n) == "Hanae, Aiko và Akira"
    with pytest.raises(ValueError):
        parse_names("Không có dấu bằng")


def test_frame_link(monkeypatch):
    rows = [cue(188.6, 189.5, "€ójsooxkh ôn lồ?"), cue(189.5, 190, "Gó sao không?")]
    assert len(review(rows, Job())) == 2
    monkeypatch.setattr("core.context_review.sample", lambda *a: ({1}, {}))
    merged = review(rows, Job(), {"path": "x"})
    assert len(merged) == 1
    assert merged[0][1]["text"] == "Có sao không?"
    assert (merged[0][1]["start"], merged[0][1]["end"]) == (188.6, 190)
    rows[1]["speaker"] = "B"
    assert len(review(rows, Job(), {"path": "x"})) == 2


def test_real_frames(clip):
    rows = [
        cue(1, 2, "Xin chào Việt Nam!"),
        cue(2, 4, "Xin chào Việt Nam!"),
        cue(4.5, 7.5, "Hẹn gặp lại bạn."),
    ]
    assert len(review(rows, Job(), clip, (0, 0.75, 1, 1))) == 2


def test_title():
    rows = [
        cue(0, 1, "Tập 8: Trở về nhà"),
        cue(1, 2, "Xin chào! Tập 8: Trở về nhà"),
        cue(2, 3, "Tập 8: Trở về nhà"),
    ]
    assert [b["text"] for _, b in review(rows, Job()) if b] == ["Xin chào!"]
    assert review(rows[:1], Job())[0][1]["text"] == rows[0]["text"]
    assert all(b for _, b in review(rows, Job(), titles=False))
