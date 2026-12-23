"""QA 1-5: subtitle parsing, timestamps, translation order, empty segments, Unicode."""
import unicodedata

import pytest

from core import subtitle_manager as sm
from core import transcript310 as transcripts
from core import translate as tr
from core.video_reader import Job
from qa_media import no_network, rows  # noqa: F401  (autouse fixture)

SRT = "1\n00:00:01,000 --> 00:00:02,500\nXin chào\n\n2\n00:00:03.040 --> 00:00:04,000\nDòng một\nDòng hai\n"
VIETNAMESE = "Ngữ điệu: ắ ằ ẳ ẵ ặ, ớ ờ ở ỡ ợ, đ Đ — “ngoặc” 中文 🎬"


# 1. parsing -----------------------------------------------------------------
def test_srt_blocks_give_ids_times_and_joined_lines():
    parsed = sm.parse_blocks(SRT)
    assert [(r["id"], r["start"], r["end"], r["text"]) for r in parsed] == [
        (1, 1.0, 2.5, "Xin chào"), (2, 3.04, 4.0, "Dòng một Dòng hai")]


@pytest.mark.parametrize("mode, text", [
    ("srt", SRT),
    ("vtt", "WEBVTT\n\n00:01.000 --> 00:02.500\nXin chào\n\n00:03.040 --> 00:04.000\nDòng một Dòng hai\n"),
    ("youtube", "0:01\nXin chào\n0:03\nDòng một Dòng hai\n"),
])
def test_every_import_mode_keeps_the_words_in_order(mode, text):
    parsed, _, _ = transcripts.parse(text, 10, mode=mode)
    assert [r["text"] for r in parsed] == ["Xin chào", "Dòng một Dòng hai"]


def test_windows_line_endings_and_byte_order_mark():
    parsed, _, _ = transcripts.parse("\ufeff" + SRT.replace("\n", "\r\n"), 10, mode="srt")
    assert len(parsed) == 2


@pytest.mark.parametrize("broken", [
    "1\n00:00:01 -> 00:00:02\nSai mũi tên\n",
    "1\n00:61:00,000 --> 00:62:00,000\nPhút 61\n",
    "Không có mốc\n",
])
def test_malformed_blocks_are_refused_with_a_reason(broken):
    with pytest.raises(ValueError):
        sm.parse_blocks(broken)


# 2. timestamps --------------------------------------------------------------
@pytest.mark.parametrize("seconds", [0, 0.001, 59.999, 60, 3599.999, 3600, 35999.999])
def test_stamp_round_trip_keeps_milliseconds(seconds):
    assert sm.seconds(sm.stamp(seconds)) == pytest.approx(seconds, abs=1e-6)


def test_export_and_reimport_keep_times_ids_and_roles(tmp_path):
    original = rows((0.001, 1.234), (100.5, 101.999))
    original[1].update(id=9, speaker="B")
    sm.transcript_txt(tmp_path / "t.txt", original)
    again = sm.read_txt(tmp_path / "t.txt")
    keys = ("id", "start", "end", "speaker", "text")
    assert [[r[k] for k in keys] for r in again] == [[r[k] for k in keys] for r in original]


def test_sequential_srt_renumbers_without_touching_source_ids(tmp_path):
    source = rows()
    source[0]["id"], source[1]["id"] = 40, 57
    sm.srt(tmp_path / "s.srt", source, sequential=True)
    assert [r["id"] for r in sm.read_srt(tmp_path / "s.srt")] == [1, 2]
    assert [r["id"] for r in source] == [40, 57]


def test_import_rejects_times_outside_the_video():
    with pytest.raises(transcripts.OutsideVideo):
        transcripts.parse(SRT, 3.5, mode="srt")


# 3. translation order -------------------------------------------------------
def numbered(count):
    return [dict(r, text=f"line {i}") for i, r in enumerate(rows(*[(i, i + 0.5) for i in range(count)]))]


def test_translation_keeps_order_and_timing_across_batches(monkeypatch):
    calls = []

    def fake(texts, code, key, target="vi"):
        calls.append(len(texts))
        return ["dịch " + t for t in texts]

    monkeypatch.setattr(tr, "google", fake)
    source = numbered(200)
    groups = tr.translate(source, "Anh", tr.GOOGLE, "fake-key", Job())
    assert len(calls) > 1 and sum(calls) == 200
    assert [b["text"] for _, b in groups] == [f"dịch line {i}" for i in range(200)]
    assert [(b["start"], b["end"], b["id"]) for _, b in groups] == [(r["start"], r["end"], r["id"]) for r in source]
    assert source[0]["text"] == "line 0"


@pytest.mark.parametrize("reply", [lambda t: t[:-1], lambda t: t + ["thừa"], lambda t: [""] * len(t)])
def test_short_long_or_blank_replies_are_refused(monkeypatch, reply):
    monkeypatch.setattr(tr, "google", lambda texts, *a, **k: reply(list(texts)))
    with pytest.raises(ValueError):
        tr.translate(numbered(3), "Anh", tr.GOOGLE, "fake-key", Job())


def test_translation_resumes_without_repeating_finished_batches(monkeypatch, tmp_path):
    seen = []

    def flaky(texts, *a, **k):
        if seen and not job.recovered:
            raise ValueError("mất mạng")
        seen.append(texts[0])
        return list(texts)

    monkeypatch.setattr(tr, "google", flaky)
    job = Job()
    job.checkpoint, job.recovered = tmp_path, False
    with pytest.raises(ValueError, match="mất mạng"):
        tr.translate(numbered(120), "Anh", tr.GOOGLE, "fake-key", job)
    job.recovered = True
    assert len(tr.translate(numbered(120), "Anh", tr.GOOGLE, "fake-key", job)) == 120
    assert seen == ["line 0", "line 90"]


# 4. empty segments ----------------------------------------------------------
@pytest.mark.parametrize("text", ["", "   ", "\u200b", "<i> </i>"])
def test_blank_lines_are_not_translated(text):
    with pytest.raises(ValueError, match="không có chữ"):
        tr.source_text(dict(text=text))


def test_blank_row_and_empty_table_fail_validation():
    bad = rows()
    bad[1]["text"] = " \u200b "
    with pytest.raises(ValueError, match="dòng 2"):
        sm.validate(bad, 10)
    with pytest.raises(ValueError, match="Chưa có phụ đề"):
        sm.validate([], 10)


@pytest.mark.parametrize("content", ["", "\n\n", "1\n00:00:01,000 --> 00:00:02,000\n"])
def test_empty_files_and_timestamp_without_words_are_refused(content):
    with pytest.raises(ValueError):
        transcripts.parse(content, 10, mode="srt")


def test_youtube_cue_with_no_words_is_skipped():
    parsed, _, _ = transcripts.parse("0:01\n[music]\n0:03\nXin chào\n", 10, mode="youtube")
    assert [r["text"] for r in parsed] == ["Xin chào"]


# 5. Unicode and Vietnamese --------------------------------------------------
def test_decomposed_vietnamese_is_normalised_to_one_form():
    decomposed = unicodedata.normalize("NFD", "Tiếng Việt được giữ nguyên")
    parsed = sm.parse_blocks(f"1\n00:00:00,000 --> 00:00:01,000\n{decomposed}\n")
    assert parsed[0]["text"] == unicodedata.normalize("NFC", decomposed)


def test_vietnamese_survives_files_with_non_ascii_names(tmp_path):
    path = tmp_path / "Thư mục phim" / "Tập 1 – Dược sư.srt"
    source = rows()
    source[0]["text"] = VIETNAMESE
    sm.srt(path, source)
    assert sm.read_srt(path)[0]["text"] == VIETNAMESE
    sm.save(path.with_suffix(".json"), source)
    assert VIETNAMESE in path.with_suffix(".json").read_text("utf-8")


def test_non_utf8_file_is_refused_not_garbled(tmp_path):
    (tmp_path / "old.txt").write_bytes("1\n00:00:00,000 --> 00:00:01,000\ncafé\n".encode("cp1252"))
    with pytest.raises(ValueError):
        sm.read_txt(tmp_path / "old.txt")
