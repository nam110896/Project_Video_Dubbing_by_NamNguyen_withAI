from core import ai_storage as a, local_review as r
from core.video_reader import Job, Cancelled
import pytest, hashlib


def test_transfer(tmp_path, monkeypatch):
    old = tmp_path / "old"
    old.write_bytes(b"old")
    t = tmp_path / "AI mới" / "model"
    sha = hashlib.sha256(b"old").hexdigest()
    a.transfer(t, [old], 3, sha, "", False, Job())
    assert old.read_bytes() == t.read_bytes()

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def raise_for_status(self):
            pass

        def iter_content(self, n):
            yield b"new"

    monkeypatch.setattr(a.requests, "get", lambda *args, **kwargs: Response())
    with pytest.raises(ValueError):
        a.transfer(t, [old], 3, sha, "", True, Job())
    j = Job(lambda *_: j.cancel())
    with pytest.raises(Cancelled):
        a.transfer(t, [old], 3, sha, "", True, j)
    assert t.read_bytes() == b"old"
    a.transfer(t, [old], 3, hashlib.sha256(b"new").hexdigest(), "", True, Job())
    assert t.read_bytes() == b"new" and old.read_bytes() == b"old"


def test_spans(monkeypatch):
    events = []
    job = Job(lambda f, s: events.append(s))
    job.focus_ids = {1, 4}
    rows = [
        dict(text="Đúng rồi", speaker="A", start=i * 2, end=i * 2 + 1) for i in range(6)
    ]
    monkeypatch.setattr(r, "check", lambda *args: True)
    monkeypatch.setattr(r, "infer", lambda *args: {"2": "", "5": ""})
    r.review(rows, [], "qwen3:4b", job)
    assert any("00:00:02–00:00:09" in msg for msg in events)
