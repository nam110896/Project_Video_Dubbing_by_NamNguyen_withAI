import time, errno, pytest
from core.feedback14 import report, reason
from core.video_reader import Job, Cancelled
from app.main_window import Window, QApplication


def test_reasons():
    assert "đầy" in reason(OSError(errno.ENOSPC, "full"))
    assert "quyền" in reason(PermissionError())
    assert "RAM" in reason(MemoryError())
    assert "RuntimeError" in reason(RuntimeError())
    assert "private" not in reason(
        RuntimeError(
            "Authorization: Bearer private\nhttps://host/?key=private\napi_key=private"
        )
    )
    assert "ABC" in report(ValueError("ABC"), "", None, "", False)[0]


def test_ffmpeg(tmp_path):
    with pytest.raises(ValueError, match="ffprobe") as e:
        Job().run([tmp_path / "missing.mp4"], probe=True)
    assert "missing.mp4" in str(e.value)


@pytest.mark.parametrize("stop", [True, False])
def test_feedback(stop, tmp_path):
    app = QApplication.instance() or QApplication([])
    w = Window()
    messages = []
    w.alert = messages.append
    w.ask = lambda *_: False
    marker = tmp_path / "voice_pending.json"
    marker.write_text("{}")
    w.pending_voice = marker

    def fail(j):
        j.report(0.5, "Tạo giọng")
        j.report(0.51, "Tạo giọng • dòng 347")
        if stop:
            while True:
                j.check()
                time.sleep(0.01)
        raise ValueError("ABC")

    w.run(fail, lambda _: None)

    def wait(cond):
        end = time.monotonic() + 5
        while cond() and time.monotonic() < end:
            app.processEvents()
            time.sleep(0.005)
        assert not cond()

    if stop:
        wait(lambda: w.worker.fraction != 51)
        w.stop.click()
    wait(lambda: w.worker is not None)
    assert marker.exists() and not w.details.isHidden()
    assert "51%" in w.status.text() and "Tiếp tục tạo giọng" in w.status.text()
    assert "347" in w.issue
    if stop:
        assert not messages and "Đã dừng theo yêu cầu" in w.status.text()
    else:
        assert "Lỗi: ABC" in w.status.text() and messages == [w.issue]
    w.run(lambda j: None, lambda _: None)
    wait(lambda: w.worker is not None)
    assert w.details.isHidden() and not w.issue
    w.close()


@pytest.mark.parametrize("workers", [1, 2])
def test_speech_failure(tmp_path, config, workers, monkeypatch):
    from tts import voice_manager as vm
    from tts.tts_cache import plan
    from core.subtitle_processor import cue

    class Bad:
        def speak(self, *args):
            raise RuntimeError("ABC")

    monkeypatch.setattr(vm, "Local", Bad)
    tasks, q = plan(
        [cue(1, 2, "Xin chào"), cue(3, 4, "Tạm biệt")],
        dict(config, workers=workers),
        tmp_path,
    )
    with pytest.raises(ValueError, match="dòng .*ABC"):
        vm.generate(tasks, {}, Job(), dict(cached=0, generated=0, failed=0), q["chars"])
