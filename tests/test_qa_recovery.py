"""QA 9: what survives when the app or a job is interrupted."""
import os

import pytest

from core import queue30
from core import subtitle_manager as sm
from qa_media import no_network  # noqa: F401


def test_job_left_running_is_paused_on_restart_and_can_run_again(tmp_path):
    first = queue30.Store(tmp_path)
    job = first.add("Tập 1", "voice", "a.mp4", {})
    assert first.claim() == job
    first.con.close()  # the app dies here

    second = queue30.Store(tmp_path)
    second.recover()
    assert second.get(job)["status"] == "paused" and "bị ngắt" in second.get(job)["note"]
    second.change(job, status="waiting")
    assert second.claim() == job


def test_only_one_job_runs_even_with_two_windows(tmp_path):
    a, b = queue30.Store(tmp_path), queue30.Store(tmp_path)
    a.add("1", "voice", "a.mp4", {})
    a.add("2", "voice", "b.mp4", {})
    assert a.claim() and b.claim() is None


def test_interrupted_save_keeps_the_previous_project(monkeypatch, tmp_path):
    path = tmp_path / "project.json"
    sm.atomic(path, "bản cũ")

    def power_cut(*args):
        raise OSError("interrupted")

    monkeypatch.setattr(os, "replace", power_cut)
    with pytest.raises(OSError):
        sm.atomic(path, "bản mới")
    assert path.read_text("utf-8") == "bản cũ" and list(tmp_path.iterdir()) == [path]
