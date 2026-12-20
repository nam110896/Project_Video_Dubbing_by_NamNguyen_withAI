import json
import pytest
from core import gpt_review as g
from core.video_reader import Job, Cancelled
from core.subtitle_processor import cue


def response(block):
    return dict(
        ref=block["ref"],
        items=[dict(id=r["id"], action="keep", text="") for r in block["rows"]],
    )


def test_batch(monkeypatch):
    rows = [cue(i, i + 1, f"xin chào {i}") for i in range(37)]
    calls = []

    def mock(key, body):
        assert key == "SECRET" and "SECRET" not in str(body) and not body["store"]
        parts = body["input"][0]["content"]
        assert len(parts) == 1
        req = json.loads(parts[0]["text"])
        calls.append(req)
        return json.dumps(response(req))

    monkeypatch.setattr(g, "send", mock)
    result = g.online(rows, "", "SECRET", Job())
    assert len(result) == 37 and len(calls) == 2 and len(calls[1]["before"]) == 3
    assert all(b is r[0] for r, b in result)


def test_paste():
    rows = [cue(0, 1, "Chào"), cue(1, 2, "Chao"), cue(2, 3, "V")]
    obj = response(json.loads(g.clipboard(rows, "").splitlines()[-1]))
    obj["items"][1].update(action="merge", text="Chào!")
    obj["items"][2]["action"] = "drop"
    groups = g.imported(rows, json.dumps(obj))
    assert groups[0][1]["end"] == 2 and groups[1][1] is None
    assert rows[0]["end"] == 1
    with pytest.raises(ValueError):
        g.imported(rows[:2], obj)
    obj["items"][1]["id"] = 1
    with pytest.raises(ValueError):
        g.imported(rows, obj)


def test_speaker():
    rows = [cue(0, 1, "Này"), cue(1, 2, "Này", speaker="B")]
    out = g.reconcile(
        rows, [dict(action="keep", text=""), dict(action="merge", text="Này")]
    )
    assert len(out) == 2 and out[1][1]["uncertain"]


def test_abort(monkeypatch):
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        g.online([cue(0, 1, "Em")], "", "", j)


def test_image(clip, monkeypatch):
    def verify(key, p):
        seq = p["input"][0]["content"]
        assert seq[-1]["image_url"].startswith("data:image/jpeg;base64,")
        return json.dumps(response(json.loads(seq[0]["text"])))

    monkeypatch.setattr(g, "send", verify)
    assert (
        len(g.online([cue(1, 3, "Xin chào")], "", "", Job(), clip, (0, 0.75, 1, 1)))
        == 1
    )


def test_dialog():
    from app.gpt_dialog import GPTDialog, QApplication

    app = QApplication.instance() or QApplication([])
    rows = [cue(1, 3, "Xin chào")]
    d = GPTDialog(None, rows, "")
    assert not d.images.isChecked()
    d.images.setChecked(True)
    assert "1 ảnh" in d.notice.text()
    d.paste.setPlainText(
        json.dumps(response(json.loads(g.clipboard(rows, "").splitlines()[-1])))
    )
    d.read_answer()
    assert d.groups[0][1] == rows[0]


def test_post(monkeypatch):
    import requests

    def fail(self, url, **opts):
        assert url == g.ENDPOINT and not opts["allow_redirects"] and not self.trust_env
        return type("Resp", (), dict(status_code=401))()

    monkeypatch.setattr(requests.Session, "post", fail)
    with pytest.raises(ValueError, match="401"):
        g.send("test", {})

def test_repeated_title():
    rows=[cue(0,1,'Vài ngày trước Tập 1'),cue(1,2,'Vài ngày truoc Tập 1')]
    actions=[dict(action='edit',text='Vài ngày trước'),dict(action='merge',text='Vài ngày trước')]
    assert len(g.reconcile(rows,actions))==1
    rows[-1]['text']='Vài ngày trước Tập 2'
    assert len(g.reconcile(rows,actions))==2
