from core.subtitle_processor import cue
from core.finishing import filter_dialogue
from core.smart_cleanup import review
from copy import deepcopy


def lines(*texts):
    return [dict(cue(i, i + 1, t), id=i + 1) for i, t in enumerate(texts)]


def cleaned(rows, **kw):
    return [x["text"] for g, x in filter_dialogue(rows, **kw) if x]


def test_repair():
    rows = lines(
        "Gậu có biết bôy giờ là mấy giờ",
        "Tôi không phỏi bác sĩ",
        "Dạ",
        "Ừ",
        "Mẹ",
        "1%",
        "12.75%",
        "2024",
        "Khổng Tử",
        "Lò sưởi",
        "Tôi nhìn thầy giáo",
    )
    orig = deepcopy(rows)
    assert cleaned(rows) == [
        "Cậu có biết bây giờ là mấy giờ",
        "Tôi không phải bác sĩ",
        "Dạ",
        "Ừ",
        "Mẹ",
        "1%",
        "12.75%",
        "Khổng Tử",
        "Lò sưởi",
        "Tôi nhìn thầy giáo",
    ]
    assert rows == orig


def test_overlap():
    rows = lines("Tôi về nhà", "Em đi học Tôi về nhà", "Em đi học")
    assert cleaned(rows) == ["Tôi về nhà", "Em đi học"]
    assert len(cleaned(rows, merge=False)) == 3
    rows[1]["speaker"] = "B"
    assert len(cleaned(rows)) == 3


def test_number_and_negation():
    for a, b in [
        ("Tôi từng nhìn thấy anh", "Tôi chưa từng nhìn thấy anh"),
        ("Còn 12 phút nữa bạn đến", "Còn 13 phút nữa bạn đến"),
        ("Hanae đến đây một chút được không", "Hange đến đây một chút được không"),
    ]:
        assert len(cleaned(lines(a, b))) == 2


def test_noise():
    assert cleaned(
        lines(
            "Tôi muốn về nhà",
            "• Ds3 •• I",
            "https://example.org",
            "Abeno-dono, Ashiya-dono",
        )
    ) == ["Tôi muốn về nhà", "Abeno-dono, Ashiya-dono"]


def test_preview():
    from app.main_window import QApplication
    from app.review_dialog import Review

    app = QApplication.instance() or QApplication([])
    rows = lines("Tôi sợ lắm", "Tôi sơ lắm")
    groups = review(rows)
    d = Review(None, groups, cautious=True)
    assert d.changed and not d.checked(0)
    d.apply()
    assert d.result_rows == rows
    d.close()


def test_names_are_hints():
    rows = lines(*(["Xin chào Ashiya"] * 22 + ["Bạn Ashiyo ơi"]))
    assert cleaned([rows[-1]]) == ["Bạn Ashiyo ơi"]
    assert any(x.get("why", "").startswith("Tên riêng") for g, x in review(rows))


def test_safe_earliest():
    a = lines("Mình nghĩ là khổng sao roi", "Mình nghĩ là không sao rồi")
    [(g, b)] = filter_dialogue(a)
    assert (
        b["start"] == 0 and b["end"] == 2 and b["text"] == "Mình nghĩ là không sao rồi"
    )
    assert g == a
