"""Duplicate grouping and noise rules of 3.1.10, with and without the ranking model."""
from copy import deepcopy
import json
from pathlib import Path
import random
import time

import pytest

from core import cleaning302 as c, duplicates3110 as dup, proof
from core.subtitle_processor import cue

LINE = "Ta sẽ đưa nàng về nhà trước khi trời tối."


@pytest.fixture(params=["no model", "stand-in ranking"], autouse=True)
def ranking(request, monkeypatch, tmp_path):
    """The real viet_rank.json is not in Git; a small stand-in covers the code path that uses it."""
    if request.param == "no model":
        monkeypatch.setattr(proof, "MODELS", tmp_path)
    else:
        text = " ".join(r["new"] for r in c.bundled()["rules"]) + Path(__file__).read_text("utf8")
        known = {w for w in proof.words(text) if dup.plausible(w)}
        (tmp_path / "viet_rank.json").write_text(json.dumps(
            dict(freq=dict.fromkeys(known, 1), bias=-2, coef=[1, 3, -3, -1, -2])), "utf8")
        monkeypatch.setattr(proof, "MODELS", tmp_path)
    proof.model.cache_clear()
    proof.rank.cache_clear()
    yield
    proof.model.cache_clear()
    proof.rank.cache_clear()


def make(*items, start=12.0):
    """Items are text, or (text, confidence, seconds, extra fields)."""
    rows = []
    for n, item in enumerate(items):
        text, conf, length, extra = (item + (.95, 1, {})[len(item) - 1:]) if isinstance(item, tuple) else (item, .95, 1, {})
        rows.append(dict(cue(start, start + length, text, conf), id=343 + 2 * n, **extra))
        start += length
    return rows


def decide(rows, **options):
    before = deepcopy(rows)
    ds = c.analyze(rows, c.snapshot314(), **options)
    assert rows == before and sorted(r["id"] for d in ds for r in d["group"]) == [r["id"] for r in rows]
    return ds


def texts(rows, **options):
    return [r["text"] for r in c.result(decide(rows, **options))]


FIVE = [("Ngươi vô tơ, chưa đến cuối thì chưa thể biết ơi sẽ trở thành phi tần.", .82, 486, 974.8, 975.8),
        ("Người in, chứa đến cuối thì chưa thể biết ơi sẽ trở thành phi tần.", .78, 488, 975.8, 976.1),
        ("Ngươi và tơ, chưa đến cuối thì chưa thể biết ơi sẽ trở thành phi tần.", .89, 489, 976.1, 977.1),
        ("Ngươi vô tơ, chứa đến cuối thì chưa thể biết gì sẽ trở thành phi tần.", .74, 491, 977.1, 977.6),
        ("Ngươi và tgo, chưa đến cuối thì chưa thể biết ơi sẽ trở thành phi tần.", .79, 492, 977.6, 978.1)]


def five():
    return [dict(cue(a, b, t, conf), id=n) for t, conf, n, a, b in FIVE]


def test_a_first_time_is_kept():
    got = c.result(decide(make("I love3 you", "I love you")))
    assert [(r["text"], r["start"], r["end"]) for r in got] == [("I love you", 12, 14)]


@pytest.mark.parametrize("junk", [None, "a U I", "4 L L ˆ", "https://example.com"])
def test_b_five_readings(junk):
    rows = five()
    if junk:  # the noise takes the first 0.2 s of the third reading
        rows[2]["start"] = 976.3
        rows.insert(2, dict(cue(976.1, 976.3, junk, .4), id=487 + 1.5))
    ds = c.analyze(rows, c.snapshot314())
    alive = [d for d in ds if d["best"]]
    assert len(alive) == 1 and len(ds) == (2 if junk else 1)
    best = alive[0]["best"]
    assert (best["start"], best["end"], best["speaker"]) == (974.8, 978.1, "A")
    assert best["source_ids"] == [486, 488, 489, 491, 492]
    assert best["text"] in [t for t, *_ in FIVE]  # never an invented sentence
    assert dup.VARIANTS in alive[0]["flags"]
    assert alive[0]["proposed"] == "Ngươi và ta, chưa đến cuối thì chưa thể biết ai sẽ trở thành phi tần."


def test_b_is_not_written_for_one_sentence():
    rows = make(("Nàng và tơ, chưa đến lúc thì đừng để ơi nhìn thấy bức thư này.", .82, 1),
                ("Nòng và tơ, chưa đến lúc thì đừng để ơi nhìn thây bức thư này.", .70, .5),
                ("a U I", .4, .2),
                ("Nàng vò tơ, chưa đến lúc thì đừng để ơi nhìn thấy bức thự này.", .75, .5))
    d, noise = decide(rows)
    assert noise["best"] is None and len(d["group"]) == 3
    assert (d["best"]["start"], d["best"]["end"]) == (12, 14.2)
    assert d["proposed"] == "Nàng và ta, chưa đến lúc thì đừng để ai nhìn thấy bức thư này."
    assert dup.VARIANTS in d["flags"]


@pytest.mark.parametrize("a,b", [
    ("Tôi muốn đi", "Tôi không muốn đi"), ("Còn 12 giây nữa", "Còn 13 giây nữa"), ("Vâng!", "Vâng!"),
    ("Hắn mang con gà về nhà cho ta.", "Hắn mang con gái về nhà cho ta."),
    ("Ngày mai ta sẽ gặp Lan ở nhà.", "Ngày mai ta sẽ gặp Lam ở nhà."),
    ("Nàng có muốn cùng ta về nhà", "Nàng có muốn cùng ta về nhà không?"),
    ("Ta đã nói là ta chưa ăn cơm.", "Ta đã nói là ta chứa ăn cơm.")])
def test_c_meaning_is_not_merged(a, b):
    ds = decide(make(a, b))
    assert [r["text"] for r in c.result(ds)] == [a, b]
    if dup.likeness(*make(a, b)) >= .7:
        assert all(any(f.startswith("OCR-70") for f in d["flags"]) for d in ds)


def test_c_people_locks_and_switches():
    for extra in (dict(speaker="B"), dict(bo_locked=True), dict(anchor=[13, 14])):
        rows = make(LINE, (LINE, .95, 1), LINE)
        rows[1].update(extra)
        assert len(texts(rows)) == 3
    assert len(texts(make(LINE, LINE), merge=False)) == 2
    assert len(texts(make(LINE, "a U I", LINE), noise=False)) == 3  # unconfirmed noise is a boundary
    assert texts(make("Con gói quà", "Con gói quà của ta đâu?"))[0] == "Con gói quà"


def test_speech_is_never_crossed():
    assert len(texts(make(LINE, "Không cần đâu.", LINE))) == 3


def test_noise_between_and_clipped_readings():
    bad = (LINE.replace("trước", "trưóc"), .6)
    assert texts(make(LINE, ("4 L L ˆ", .4), bad)) == [LINE]
    assert texts(make(bad, LINE)) == [LINE]
    assert texts(make((LINE[3:], .7), LINE)) == [LINE]
    assert texts(make((LINE[:-5], .7), LINE)) == [LINE]
    assert texts(make(LINE, (LINE[:-5], .7))) == [LINE]


def test_no_chain_to_a_different_meaning():
    # Each neighbour is similar, but the last one no longer matches the first.
    a = "Ta muốn mua bàn gỗ này cho cha."
    b = (a.replace("bàn", "bản"), .7)
    last = (a.replace("bàn", "bản").replace("mua", "xua").replace("gỗ", "vỗ"), .9)
    got = texts(make(a, b, last))
    assert got[0] == a and got[-1] == last[0] and len(got) >= 2


def test_window_starts_at_the_first_reading():
    for shift, expected in ((5, 1), (5.01, 2)):
        rows = make(LINE, LINE)
        rows[1].update(start=12 + shift, end=13 + shift)
        assert len(texts(rows)) == expected


def test_seventy_percent():
    # 2*M/T with 20 characters on each side: 14 equal characters are exactly 70%.
    base = "abcdefghijklmnopqrst"
    for same, expected in ((13, False), (14, True), (15, True)):
        rows = make(base, base[:same] + "0" * (20 - same))
        score = dup.likeness(*rows)
        assert score == pytest.approx(same / 20)
        assert (score >= dup.THRESHOLD) is expected
        ds = [dict(group=[r], best=r, flags=[]) for r in rows]
        dup.flag_pairs(ds)
        assert [bool(d["flags"]) for d in ds] == [expected] * 2
        if expected:
            assert f"{same * 5}%" in ds[0]["flags"][0]
    assert dup.percent(.6999) == "69%"


def test_noise_and_short_speech():
    speech = ["Ừ", "Đi!", "A!", "12 tuổi", "Dạ", "13%", "OK"]
    assert texts(make(*speech)) == speech
    junk = ["4 L L ˆ", "a U I", "1 2 3 d f r", "~~ ^^ ||", "https://example.com/a"]
    assert texts(make("Ta đã về.", *junk)) == ["Ta đã về."]
    assert texts(make("Xin chào bit.ly/abc", "Ta đã về."))[0] == "Xin chào"


def test_repeated_advert_and_title():
    rows = []
    for scene in range(4):
        rows += make("Đăng ký kênh để ủng hộ nhóm dịch", f"Câu thoại số {'một hai ba bốn'.split()[scene]}.",
                     "Dược Sư Tự Sự", "Ta không biết.", start=100 * scene)
    for n, r in enumerate(rows):
        r["id"] = n + 1
    ds = decide(rows)
    kept = texts(rows)
    assert not any("Đăng ký" in t for t in kept)
    assert kept.count("Dược Sư Tự Sự") == 4 and kept.count("Ta không biết.") == 4
    assert all(dup.REPEATED in d["flags"] for d in ds if d["best"] and d["best"]["text"] == "Dược Sư Tự Sự")
    assert not any(dup.REPEATED in d["flags"] for d in ds if d["best"] and d["best"]["text"] == "Ta không biết.")
    # A single mention can be real speech, so it stays and is only flagged.
    d = decide(make("Đăng ký kênh giúp ta nhé."))[0]
    assert d["best"] and dup.ADVERT in d["flags"]


def test_saved_jobs_keep_their_rules():
    cfg = c.snapshot314()
    cfg.pop("group3110")
    rows = make(LINE, "a U I", LINE)
    assert len(c.result(c.analyze(rows, cfg))) == 2
    assert len(texts(rows)) == 1


SPEECH = ["Đại nhân đã trở về từ kinh thành rồi.", "Ta không tin những lời hắn nói hôm qua.",
          "Còn 12 người đang chờ ngoài cổng.", "Nàng hãy nghỉ ngơi cho khỏe đi.", "Vâng.",
          "Ngươi biết ai đã lấy bức thư đó không?", "Chuyện này chưa kết thúc đâu.", "Đi thôi!"]


def damaged_film(count, seed=7):
    """Synthetic film with known truth: (rows, expected lines with first start and last end)."""
    rng = random.Random(seed)
    rows, truth, t = [], [], 0.0
    for n in range(count):
        line = SPEECH[n % len(SPEECH)]
        first = t
        for reading in range(rng.choice((1, 1, 2, 3)) if len(line.split()) >= 5 else 1):
            if reading and rng.random() < .4:
                rows.append(cue(t, t + .2, rng.choice(("a U I", "4 L L ˆ", "1 2 3 d f r")), .4))
                t += .2
            text = line
            if reading:
                words = line.split()
                k = rng.randrange(1, len(words) - 1)
                if words[k].isalpha() and words[k].islower() and words[k] not in dup.KEEP:
                    words[k] += "q"  # not a Vietnamese syllable
                text = " ".join(words)
            rows.append(cue(t, t + .6, text, .93 if not reading else .7))
            t += .6
        truth.append((line, round(first, 3), round(t, 3)))
        t += .5
    for i, r in enumerate(rows):
        r["id"] = 3 * i + 1
    return rows, truth


def test_film_keeps_every_line_and_is_stable():
    rows, truth = damaged_film(400)
    got = c.result(decide(rows))
    assert [(r["text"], r["start"], r["end"]) for r in got] == truth
    again = c.result(c.analyze(got, c.snapshot314()))
    assert again == got


def test_long_film_is_fast():
    rows, _ = damaged_film(5000)
    start = time.monotonic()
    decide(rows)
    assert time.monotonic() - start < 40
