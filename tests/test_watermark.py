import time, json
from PIL import Image, ImageDraw, ImageFont
from core.video_reader import Job, probe
from core.frame_stream import stream
from core.ocr_engine import OCR
from core.video_exporter import export
from app.main_window import Window, QApplication
from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
import numpy as np


def test_text(work):
    img = Image.new("RGB", (960, 540), "#152535")
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("DejaVuSans.ttf", 38)
    draw.text((32, 443), "bit.ly/anime", font=font, fill="white")
    draw.text((400, 443), "Xin chào Việt Nam!", font=font, fill="white")
    img.save(work / "mask.png")
    job = Job()
    p = work / "test_mask.mp4"
    job.run(["-loop", 1, "-i", work / "mask.png", "-t", 1, "-pix_fmt", "yuv420p", p])
    v = probe(p, job)

    def first():
        with stream(v, (0, 0.75, 1, 1), 1, 0, job, 1) as frames:
            return next(frames)

    before = first()
    v["masks"] = [(0, 0.8, 0.33, 0.95)]
    after = first()
    assert before[:, 0:300].max() > 200 and after[30:100, :300].max() == 0
    assert np.array_equal(before[:, 390:], after[:, 390:])
    reader = OCR("Tesseract")
    text = reader.read(after, (0, 0, 1, 1))[0]
    print(text)
    assert "Việt Nam" in text and "anime" not in text


def test_drag(clip):
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.show()
    try:
        w.load(clip["path"])
        view = w.player.view
        until = time.monotonic() + 10
        while time.monotonic() < until and (w.worker or view.area.isEmpty()):
            app.processEvents()
            time.sleep(0.02)
        w.importer.set_roi((0.1, 0.6, 0.9, 1))
        w.importer.mark.click()
        assert view.marking
        a = view.area.topLeft()
        QTest.mousePress(view, Qt.LeftButton, pos=a + QPoint(12, 12))
        QTest.mouseRelease(view, Qt.LeftButton, pos=a + QPoint(75, 36))
        assert not view.marking and len(w.video["masks"]) == 1
        assert w.importer.selected_roi() == (0.1, 0.6, 0.9, 1)
        assert w.output.delogo.isEnabled()
        w.output.delogo.setChecked(True)
        saved = json.loads(json.dumps(w.project()))
        assert saved["delogo"] and saved["video"]["masks"]
        w.importer.undo_mask.click()
        assert not w.video["masks"] and not w.output.delogo.isChecked()
    finally:
        w.close()


def test_export_mask(clip, rows, voices, opt, work):
    video = dict(clip, masks=[(0, 0, 0.1, 0.1), (0.2, 0.74, 0.8, 0.94)])
    path = export(
        video, rows, voices, dict(opt, delogo=True, quality=0), work, "masked", Job()
    )
    out = probe(path, Job())
    with stream(out, (0, 0.75, 1, 1), 1, 2, Job(), 1) as frames:
        img = next(frames)
        assert img[:, 300:600].max() < 150
    assert out["audio"] == "aac"
