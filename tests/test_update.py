from app.main_window import Window, QApplication
from core.video_reader import Job, probe
from core.subtitle_detector import scan
from core.continuity import combine
from core.subtitle_processor import cue
from PySide6.QtTest import QTest
from PySide6.QtCore import QPoint, Qt
import time, pytest


def wait(app, condition):
    start = time.monotonic()
    while not condition() and time.monotonic() - start < 25:
        app.processEvents()
        time.sleep(0.01)
    assert condition()


@pytest.fixture(scope="module")
def av1(work, clip):
    f = work / "av1 Việt.mp4"
    Job().run(
        [
            "-i",
            clip["path"],
            "-f",
            "lavfi",
            "-i",
            "sine=duration=8",
            "-c:a",
            "aac",
            "-c:v",
            "libaom-av1",
            "-cpu-used",
            8,
            "-threads",
            3,
            "-r",
            24,
            f,
        ]
    )
    return probe(f, Job())


def test_preview(av1, work):
    app = QApplication.instance() or QApplication([])
    w = Window()
    errors = []
    w.alert = errors.append
    w.show()
    w.load(av1["path"])
    try:
        wait(app, lambda: not w.worker and not w.player.view.image.isNull())
        w.tabs.setCurrentIndex(1)
        w.player.scrub(2000)
        view = w.player.view

        def has_text():
            img = view.image
            return (
                any(img.pixelColor(x, 446).red() > 170 for x in range(320, 640, 2))
                if img.width() == 960
                else False
            )

        wait(app, has_text)
        a = view.area
        pt = lambda x, y: QPoint(
            a.x() + int(a.width() * x), a.y() + int(a.height() * y)
        )
        QTest.mousePress(view, Qt.LeftButton, pos=pt(0.18, 0.74))
        QTest.mouseRelease(view, Qt.LeftButton, pos=pt(0.82, 0.93))
        assert view.roi == pytest.approx((0.18, 0.74, 0.82, 0.93), abs=0.012)
        w.importer.test(w.ocr.result)
        wait(app, lambda: not w.worker)
        assert "Việt" in w.ocr.result.text(), (w.ocr.result.text(), errors)
        w.ocr.go(False)
        wait(app, lambda: not w.worker)
        assert not errors
        assert len(w.editor.rows()) == 2
        assert not w.ocr.crop.pixmap().isNull()
        w.player.start_play()
        wait(app, lambda: w.player.last_live > 0 and w.player.seek.value() > 2180)
        assert probe(w.player.last_proxy, Job())["audio"] == "aac"
        w.player.pause()
    finally:
        w.close()


def test_five_seconds(work, clip):
    still = work / "still.mp4"
    j = Job()
    j.run(
        [
            "-ss",
            2,
            "-i",
            clip["path"],
            "-f",
            "lavfi",
            "-i",
            "sine=duration=8",
            "-c:a",
            "aac",
            "-vf",
            "trim=end_frame=1,tpad=stop_mode=clone:stop_duration=14",
            "-c:v",
            "libx264",
            still,
        ]
    )
    rows = scan(probe(still, j), (0, 0.75, 1, 1), "PaddleOCR", 0.2, 0.8, j, folder=work)
    assert len(rows) == 1 and rows[0]["end"] > 13 and "Việt" in rows[0]["text"]


def test_repeat_logic():
    s = "Tôi sẽ quay lại ngay."
    assert len(combine([cue(0, 5, s), cue(5, 10, s.upper()), cue(10.2, 15, s)])) == 1
    assert len(combine([cue(0, 5, s), cue(6, 10, s)])) == 2
    assert len(combine([cue(0, 5, s), cue(5, 10, s, speaker="B")])) == 2
    assert (
        len(
            combine(
                [cue(0, 5, "Có 1234 người ở đây"), cue(5, 10, "Có 1235 người ở đây")]
            )
        )
        == 2
    )
    assert (
        combine([cue(0, 5, s), cue(5, 10, s + " Chờ tôi nhé.")])[1]["text"]
        == "Chờ tôi nhé."
    )
