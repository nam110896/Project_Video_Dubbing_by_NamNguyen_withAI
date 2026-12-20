from core.finishing import *
from core.video_reader import probe, Job
from core.subtitle_manager import validate, cue
from core.video_exporter import export
import pytest
import soundfile as sf
import numpy as np


def test_symbols():
    assert (
        strip_symbols('“Xin chào!” = "Bạn khỏe không?"...') == "Xin chào Bạn khỏe không"
    )
    assert strip_symbols("Số 3.14!") == "Số 3.14"
    assert strip_symbols("Tôi! Hỏi?", "!") == "Tôi Hỏi?"


def test_70():
    a = cue(1, 2, "Mừng con đã về, về trễ quó nhí!", 0.98)
    b = cue(2, 4, "Mừng con đã về, về trễ quá nhỉ!", 0.80)
    pair = suggest([a, b])
    assert (
        len(pair) == 1
        and pair[0][1]["text"] == b["text"]
        and pair[0][1]["start"] == 1
        and pair[0][1]["end"] == 4
    )
    assert len(suggest([a, dict(b, speaker="B")])) == 2
    assert len(suggest([a, dict(b, start=3)])) == 2
    assert not close_match(
        cue(1, 2, "Tôi muốn về nhà"), cue(2, 3, "Tôi không muốn về nhà")
    )
    assert not close_match(cue(1, 2, "Còn 10 phút nữa"), cue(2, 3, "Còn 11 phút nữa"))


def test_tail(clip, work, opt):
    p = work / "câu cuối.wav"
    sf.write(p, np.sin(2 * np.pi * 440 * np.arange(48000) / 24000) * 0.35, 24000)
    r = [cue(7.7, 8, "Chào")]
    changed = extend_last(r, [p], 8)
    assert changed[0]["end"] > 9.7 and r[0]["end"] == 8
    validate(changed, 8)
    with pytest.raises(ValueError):
        validate(changed + [cue(7.9, 8, "test")], 8)
    folder = export(clip, changed, [p], opt, work, "longer", Job())
    target = folder
    v = probe(target, Job())
    assert abs(v["duration"] - changed[0]["end"]) < 0.15
    Job().run(["-i",target,work/"tail.wav"])
    data, sr = sf.read(work/"tail.wav")
    assert abs(data[int(9.3 * sr) : int(9.6 * sr)]).max() > 0.01
    import cv2

    cap = cv2.VideoCapture(str(target))
    cap.set(cv2.CAP_PROP_POS_MSEC, 9400)
    assert cap.read()[0]
    cap.release()


def test_key(monkeypatch):
    from core import gpt_review as api
    from app.gpt_dialog import QApplication, GPTDialog
    from PySide6.QtTest import QTest

    app = QApplication.instance() or QApplication([])

    def fake(k, payload, timeout):
        assert (
            k == "demo"
            and payload["store"] == False
            and payload["input"] == "Reply with exactly OK"
        )
        return "OK"

    monkeypatch.setattr(api, "send", fake)
    d = GPTDialog(None, [], "")
    d.key.setText("demo")
    d.test_button.click()
    for _ in range(100):
        QTest.qWait(10)
        if not d.worker:
            break
    assert "Thành công" in d.test_result.text()
    d.close()
