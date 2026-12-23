import json
import pytest

from core import queue30


def test_total_counts_every_attempt_but_not_pauses(tmp_path, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(queue30.time, "time", lambda: now[0])
    db = queue30.Store(tmp_path)

    def at(value, **change):
        now[0] = value
        db.change(i, **change)

    i = db.add("tap 1", "voice", "src", {})
    db.claim()
    at(160, status="paused")
    at(900, status="waiting")
    db.claim()
    at(930, status="done")
    assert db.run_seconds() == {i: 90}
    db.add("tap 1", "voice", "src", {}, edit=i)
    assert db.run_seconds() == {}
    assert queue30.clock(3725) == "1:02:05"


def test_finished_voices_become_one_mp4_job_each(tmp_path):
    db = queue30.Store(tmp_path / "q")
    track = tmp_path / "a.mp3"
    track.write_bytes(b"x")
    track.with_suffix(".timing.json").write_text("{}")
    cfg = dict(settings={"k": 1}, video="v.mp4", sig=[1, 2], text="old", track=None)
    ready = db.add("tap 1", "voice", "src", cfg)
    lost = db.add("tap 2", "voice", "src", cfg)
    db.add("tap 3", "voice", "src", cfg)
    db.change(ready, status="done", output=str(track))
    db.change(lost, status="done", output=str(tmp_path / "gone.mp3"))
    assert db.add_voice_exports() == (1, 1)
    job = db.all()[-1]
    saved = json.loads(job["config"])
    assert (job["mode"], job["status"], saved["track"]) == ("mux301", "waiting", str(track))
    assert saved["track_sig"] == queue30.signature(track) and "text" not in saved
    assert db.add_voice_exports() == (0, 2)
