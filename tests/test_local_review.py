import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import pytest
from core import local_review as ai
from core.video_reader import Job, Cancelled
from core.subtitle_manager import read_srt


def test_roundtrip(monkeypatch,tmp_path):
    calls = []

    class Server(BaseHTTPRequestHandler):
        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert d["model"] == "qwen3:4b"
            if self.path == "/api/show":
                payload = [dict(model_info={"x": 1})]
            elif self.path == "/api/pull":
                payload = [
                    dict(status="pulling", total=2500000000, completed=600000000),
                    dict(status="success"),
                ]
            else:
                assert self.path == "/api/chat"
                packet = json.loads(d["messages"][1]["content"])
                calls.append(packet)
                keys = d["format"]["required"]
                assert keys == list(packet["duyet"])
                resp = json.dumps(
                    {
                        k: "Mừng con đã về, về trễ quá nhỉ!" if k == "1" else ""
                        for k in keys
                    },
                    ensure_ascii=False,
                )
                payload = [
                    dict(message=dict(content=resp[:6]), done=False),
                    dict(message=dict(content=resp[6:]), done=True),
                ]
            self.send_response(200)
            self.end_headers()
            for data in payload:
                self.wfile.write((json.dumps(data) + "\n").encode())

    local = ThreadingHTTPServer(("127.0.0.1", 0), Server)
    thread = threading.Thread(target=local.serve_forever, daemon=True)
    thread.start()
    conn = ai.http.client.HTTPConnection

    def connect(host, port, **kwargs):
        assert (host, port) == ("127.0.0.1", 11434)
        return conn(host, local.server_port, **kwargs)

    monkeypatch.setattr(ai.http.client, "HTTPConnection", connect)
    try:
        # Standalone fixture independent of the developer's private video.
        from core.subtitle_manager import srt
        from core.subtitle_processor import cue
        sample=tmp_path/"review.srt"
        srt(sample,[cue(i,i+.9,f"Đây là dòng thứ {i}.") for i in range(44)])
        rows=read_srt(sample)
        rows[0]["text"] = "Mừng con đã về, về trễ quó nhí!"
        ai.download(ai.MODELS[0], Job())
        groups = ai.review(rows, [], ai.MODELS[0], Job())
        assert len(rows) == len(groups) == 44
        assert [k for c in calls for k in c["duyet"]] == list(map(str, range(1, 45)))
        assert len(calls[1]["truoc"]) == len(calls[1]["sau"]) == 3
        assert groups[0][1]["text"].endswith("quá nhỉ!")
        for (g, b), r in zip(groups, rows):
            assert g[0] is r
            for k in ["start", "end", "speaker"]:
                assert b[k] == r[k]
    finally:
        local.shutdown()
        local.server_close()


def test_risk():
    for text in ["Tôi có 12 đồng", "Tôi không có 10 đồng", "?"]:
        assert ai.suggestion(dict(text="Tôi có 10 đồng"), text)["uncertain"]


def test_cloud_block(monkeypatch):
    monkeypatch.setattr(
        ai,
        "request",
        lambda *a: iter([dict(remote_host="example", model_info={"a": 1})]),
    )
    with pytest.raises(ValueError):
        ai.check(ai.MODELS[0], Job())


def test_cancel():
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        ai.check(ai.MODELS[0], j)


def test_partial(monkeypatch):
    monkeypatch.setattr(ai, "check", lambda *a: None)
    monkeypatch.setattr(ai, "infer", lambda *a: None)
    rows = [dict(text="Xin chào", speaker="A")] * 5
    with pytest.raises(ValueError, match="dòng 1"):
        ai.review(rows, [], ai.MODELS[0], Job())


def test_dialog(monkeypatch):
    from app.main_window import QApplication, Window
    from app.review_dialog import Review, QDialog

    app = QApplication.instance() or QApplication([])
    w = Window()
    monkeypatch.setattr(QDialog, "exec", lambda s: 0)
    monkeypatch.setattr(w, "run", lambda fn, done: done(fn(Job())))
    w.editor.local_ai()
    r = dict(text="Có 1 người", start=1)
    d = Review(w, [([r], ai.suggestion(r, "Có 2 người"))], cautious=True)
    assert not d.checked(0)
    d.apply()
    assert d.result_rows == [r]
    w.close()
