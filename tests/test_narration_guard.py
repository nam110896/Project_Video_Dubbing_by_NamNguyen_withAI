"""FEAT-017: an external MP3 is only accepted when its saved table still matches."""
import json

import pytest

from core import narration

ROWS = [dict(start=0.0, end=1.0, text="Xin chào", speaker="A"),
        dict(start=2.0, end=3.0, text="Hẹn gặp lại", speaker="B")]


@pytest.fixture
def track(tmp_path):
    path = tmp_path / "voice.mp3"
    times = narration.times(ROWS)
    path.with_suffix(".timing.json").write_text(json.dumps(dict(
        original=times, fitted=times, pace=[1, 1], text=narration.signature(ROWS),
        fingerprints=narration.fingerprints(ROWS))), "utf-8")
    return path


def changed(**values):
    return [ROWS[0], dict(ROWS[1], **values)]


def test_matching_table_is_accepted(track):
    assert narration.verify(track, ROWS)["pace"] == [1, 1]


@pytest.mark.parametrize("rows, message", [
    (ROWS[:1], "Bảng thoại có 1 dòng"),
    (changed(text="Tạm biệt"), "Dòng 2 khác lời"),
    (changed(speaker="C"), "Dòng 2 khác lời"),
    (changed(start=9.0, end=10.0), "Dòng 2 khác thời gian"),
])
def test_different_table_is_refused(track, rows, message):
    with pytest.raises(ValueError, match=message):
        narration.verify(track, rows)


def test_mp3_without_timing_file_is_left_to_the_caller(tmp_path):
    assert narration.verify(tmp_path / "other.mp3", ROWS) is None
