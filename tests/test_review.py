from core.proof import proposals, similar, noise, repair
from core.subtitle_processor import cue
from core.subtitle_detector import clean_scan
from app.review_dialog import Review
from PySide6.QtWidgets import QApplication


def pair():
    return [
        cue(130.5, 131.6, "Mừng con đã về, về trễ quó nhí!", 0.94),
        cue(131.6, 133, "Mừng con đã về, về trễ quá nhỉ!", 0.78),
    ]


def test_correct():
    rows = pair()
    for out in [[b for _, b in proposals(rows)], clean_scan(rows, True)]:
        assert len(out) == 1 and out[0]["text"] == rows[1]["text"]
        assert (out[0]["start"], out[0]["end"]) == (130.5, 133)
    assert len(clean_scan(rows, False)) == 2
    assert repair("Mẹ có thể giúp con được không?") == "Mẹ có thể giúp con được không?"
    assert repair("Hôm ngy nhất định mình sẽ...") == "Hôm nay nhất định mình sẽ..."


def test_noise():
    for s in ["V", "13%", "m", "I9", "_.“ 3"]:
        assert noise(s, 0.1, 0.86)
    for s in ["Dạ", "Ừ", "Mẹ", "Ơ", "Hả?", "Đi!"]:
        assert not noise(s, 0.1, 0.24)
    assert not noise("13%", 2, 0.94)


def test_keep():
    for a, b in [
        ("Em sẽ đi học vào ngày mai", "Em sẽ đi học vào ngày kia"),
        ("Mình sẽ về trong 5 phút", "Mình sẽ về trong 6 phút"),
        ("Tôi sẽ đến", "Tôi sẽ không đến"),
        ("Sáng mai tôi sẽ đưa con đi học", "Sáng mai tôi sẽ đưa em đi học"),
    ]:
        assert not similar(a, b)
    for key, value in [("speaker", "B"), ("start", 132.5)]:
        r = pair()
        r[1][key] = value
        assert len(proposals(r)) == 2


def test_dialog():
    app = QApplication.instance() or QApplication([])
    r = pair() + [cue(140, 140.1, "V")]
    d = Review(None, proposals(r))
    d.mark(False)
    d.apply()
    assert d.result_rows == r
    d.mark(True)
    d.apply()
    assert len(d.result_rows) == 1 and d.result_rows[0]["status"] == "approved"


def test_phrases():
    for text in [
        "Cơ thể mệt mỏi",
        "Tôi có thể làm được",
        "Con đi học",
        "Ngày mai tôi sẽ đến",
    ]:
        assert repair(text) == text
    assert (
        repair("Mừng con đã về, về trễ quá, nhỉ!") == "Mừng con đã về, về trễ quá nhỉ!"
    )


def test_scan_restore(clip, work):
    from core.video_reader import Job
    from core.subtitle_detector import scan

    result, raw = scan(
        clip, (0, 0.75, 1, 1), "Việt HD", 2, 0.8, Job(), folder=work, keep_raw=True
    )
    assert len(result) == 2 and len(raw) >= 2 and "Việt Nam" in result[0]["text"]
