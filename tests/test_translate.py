import json
import pytest, requests
from core import translate as tr
from core.video_reader import Job, Cancelled
from core.subtitle_processor import cue
from core.subtitle_manager import read_srt, srt
from app.main_window import QApplication, Window
from app.review_dialog import Review, QDialog


@pytest.mark.parametrize(
    "lang,source,code",
    [
        ("Trung giản thể", "欢迎回家", "zh-CN"),
        ("Trung phồn thể", "歡迎回家", "zh-TW"),
        ("Nhật", "おかえり", "ja"),
        ("Hàn", "어서 와", "ko"),
        ("Anh", "Welcome home", "en"),
        ("Tự nhận diện", "Welcome home", None),
    ],
)
def test_google(lang, source, code, monkeypatch, tmp_path):
    rows = [cue(1, 3, source, speaker="B")]

    def post(self, url, **kw):
        assert not self.trust_env and not kw["allow_redirects"]
        assert kw["headers"]["X-Goog-Api-Key"] == "test-key"
        assert url == tr.URL
        data = kw["json"]
        assert (
            data["q"] == [source]
            and data["target"] == "vi"
            and data.get("source") == code
        )
        resp = requests.Response()
        resp.status_code = 200
        resp._content = json.dumps(
            dict(data=dict(translations=[dict(translatedText="Mừng con về!")]))
        ).encode()
        return resp

    monkeypatch.setattr(requests.Session, "post", post)
    result = tr.translate(rows, lang, tr.GOOGLE, "test-key", Job())[0][1]
    assert (
        result["start"] == 1
        and result["speaker"] == "B"
        and result["end"] == 3
        and result["original"] == source
    )
    srt(tmp_path / "vi.srt", [result])
    assert read_srt(tmp_path / "vi.srt")[0]["text"] == "Mừng con về!"


def test_batch(monkeypatch):
    monkeypatch.setattr(tr.local_review, "check", lambda *a: None)

    def fake(model, d, job, prompt):
        return {k: "Chào " + k for k in reversed(d["duyet"])}

    monkeypatch.setattr(tr.local_review, "infer", fake)
    rows = [cue(i, i + 1, "Hello " + str(i + 1)) for i in range(44)]
    result = tr.translate(rows, "Anh", "qwen3:4b", "", Job())
    assert [b["text"] for g, b in result] == ["Chào " + str(i + 1) for i in range(44)]


def test_fail(monkeypatch):
    rows = [cue(1, 2, "Hello")]

    def fake(*a, **kw):
        r = requests.Response()
        r.status_code = 403
        return r

    monkeypatch.setattr(requests.Session, "post", fake)
    with pytest.raises(ValueError, match="403"):
        tr.translate(rows, "Anh", tr.GOOGLE, "secret", Job())
    assert rows[0]["text"] == "Hello"
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        tr.translate(rows, "Anh", tr.GOOGLE, "key", j)


def test_ui(monkeypatch):
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.video = dict(duration=4)
    w.editor.fill([cue(0, 2, "Good morning")])
    w.ocr.engine.setCurrentText("Anh")

    def dialog(d):
        if isinstance(d, Review):
            d.apply()
            return 1
        from PySide6.QtWidgets import QComboBox

        d.findChildren(QComboBox)[1].setCurrentIndex(1)
        return 1

    monkeypatch.setattr(QDialog, "exec", dialog)
    monkeypatch.setattr(tr.local_review, "check", lambda *a: None)
    monkeypatch.setattr(tr.local_review, "infer", lambda *a: {"1": "Chào buổi sáng"})
    w.run = lambda fn, done: done(fn(Job()))
    w.editor.translate("Anh")
    assert w.editor.rows()[0]["text"] == "Chào buổi sáng"
    w.ask = lambda *a: True
    w.editor.undo_review()
    assert w.editor.rows()[0]["text"] == "Good morning"
    w.close()
