import pytest
from core.noise import strip_noise
from core import local_review
from core.video_reader import Job
from core.subtitle_processor import cue
from core.subtitle_detector import scan
from app.subtitle_ocr_tab import frequency
from app.main_window import Window, QApplication


@pytest.mark.parametrize(
    "s",
    [
        "1#",
        "2051! HHÿ — mm",
        "bi†.ly /onimevietsubtv",
        "bit.ly/animeviefsubty",
        "bii.ty/ammevietsub",
        "L Ì",
        "https://test.example/abc",
        "www.example.com",
        "bi†.Iy / đẫïmovit¡ b†v",
        "bit.ly7anlmevietsublv",
    ],
)
def test_drop(s):
    assert not strip_noise(s)


@pytest.mark.parametrize(
    "s",
    [
        "Ừ",
        "À!",
        "Không!",
        "Tôi còn 10% pin.",
        "Cha!",
        "Gì vậy?",
        "Ngon quá.",
        "안녕하세요",
    ],
)
def test_preserve(s):
    assert strip_noise(s + " bit.ly/animevietsubtv") == s


@pytest.mark.parametrize("seconds", [1, 2, 3, 5])
def test_slow(clip, seconds, work, monkeypatch):
    rate = frequency(f"1 lần / {seconds} giây")
    times = []
    from core.continuity import Screen

    def read(self, img, now):
        assert img.shape[:2] == (135, 480)
        times.append(now)
        return ("Xin chào Việt Nam!", 0.97, 0.5)

    monkeypatch.setattr(Screen, "read", read)
    scan(
        clip,
        (0.25, 0.75, 0.75, 1),
        "Tesseract",
        rate,
        0.8,
        Job(),
        folder=work,
        filter_noise=True,
    )
    assert times == pytest.approx(list(range(0, 8, seconds)))


def test_roi_guard():
    app = QApplication.instance() or QApplication([])
    w = Window()
    with pytest.raises(ValueError):
        w.importer.selected_roi()
    w.importer.set_roi((0, 0, 1, 1))
    with pytest.raises(ValueError):
        w.importer.selected_roi()
    w.importer.set_roi((0.2, 0.8, 0.7, 0.95))
    assert w.importer.selected_roi() == (0.2, 0.8, 0.7, 0.95)
    w.close()


def test_free(monkeypatch):
    monkeypatch.setattr(local_review, "check", lambda *a: True)
    monkeypatch.setattr(local_review, "infer", lambda *a: {"1": "__DROP__", "2": ""})
    rows = [
        cue(0, 1, "bit.ly/animevietsubtv"),
        cue(1, 2, "random"),
        cue(2, 3, "Cha! bit.ly/animevietsubtv"),
    ]
    result = local_review.review_clean(rows, [], "qwen3:4b", Job())
    assert result[0][1] is result[1][1] is None
    assert result[2][1]["text"] == "Cha!" and result[2][1]["start"] == 2
