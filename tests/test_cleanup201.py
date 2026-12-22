import pytest, unicodedata
from core.subtitle_processor import cue
from core.transcript_cleanup import after_review, symbol_noise, repeated
from app.main_window import QApplication, Window
from app.subtitle_ocr_tab import frequency

text = "Mừng con đã về nhà, hôm nay trời mưa rất lớn mà con lại về trễ quá nhỉ!"


@pytest.mark.parametrize(
    "value,expected",
    [
        ("@#$ab", False),
        (" @ $ # % ab", True),
        ("^^^=@@@___", True),
        ("Ừ...!", False),
        ("!!", True),
        ("A-------", True),
        ("Giảm 13%!", False),
        ("괜찮아?", False),
        ("没事！", False),
        (unicodedata.normalize("NFD", "Đã về rồi!"), False),
    ],
)
def test_symbols(value, expected):
    assert symbol_noise(value) == expected


def test_best():
    a = cue(1, 3, text.replace("quá nhỉ", "quó nhí"), 0.65)
    b = cue(4, 6, text, 0.98)
    c = cue(6, 8, text, 0.89)
    result = after_review([a, b, c])
    assert len(result) == 1 and result[0]["text"] == text
    assert (
        result[0]["confidence"] == 0.98
        and result[0]["start"] == 1
        and result[0]["end"] == 8
    )
    assert a["end"] == 3 and b["start"] == 4
    assert after_review([a, b], {0}) == [a, b]
    assert len(after_review([a, b, dict(c, start=6.001)])) == 2


def test_guards():
    a = cue(1, 3, text)
    b = cue(3, 6, text)
    assert repeated(a, b)
    for variant in [
        dict(b, speaker="C"),
        dict(b, start=6.01),
        dict(b, text=text.replace("lại", "không")),
        dict(b, text=text + " Còn ai nữa?"),
    ]:
        assert not repeated(a, variant)
    assert not repeated(dict(a, text=text + " 11"), dict(b, text=text + " 12"))
    assert not repeated(dict(a, text="a" * 50), dict(b, text="a" * 50))
    assert repeated(dict(a, text="a" * 51), dict(b, text="a" * 51))


def test_manual():
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.ask = lambda *_: True
    assert (
        w.ocr.fps.findText("1 lần / 1 giây") >= 0 and frequency("1 lần / 1 giây") == 1
    )
    rows = [cue(1, 3, text), cue(4, 6, text), cue(7, 8, "@#@#%$=A")]
    # Exercise after_review explicitly, independent of the saved VietCheck preference.
    w.editor.vietcheck.blockSignals(True)
    w.editor.vietcheck.setChecked(False)
    w.editor.vietcheck.blockSignals(False)
    w.editor.import_rows(rows)
    assert len(w.editor.rows()) == 2
    w.editor.suggest(rows, [([r], r) for r in rows], "AI cục bộ")
    assert len(w.editor.rows()) == 1
    w.editor.undo_review()
    assert len(w.editor.rows()) == 3
    w.close()
