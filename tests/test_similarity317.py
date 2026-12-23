from core import cleaning302 as c
from core.subtitle_processor import cue
from copy import deepcopy
import pytest


def decide(*texts, mode="balanced", merge=True, legacy=False):
    rows=[dict(cue(12+i,13+i,t),id=343+i) for i,t in enumerate(texts)]
    cfg=c.snapshot314(mode)
    if legacy:cfg.pop("pairs317",None)
    before=deepcopy(rows)
    ds=c.analyze(rows,cfg,merge=merge)
    assert rows==before==[r for d in ds for r in d["group"]]
    return ds


def test_alternating_ocr_keeps_first_slot():
    good="Ra vậy, nó dùng chi tiết bằng kim loại để tạo ra tia lửa."
    bad=good.replace("Ra","Rơ")
    ds=decide(bad,good,bad,good)
    assert len(ds)==1
    r=ds[0]["best"]
    assert (r["text"],r["id"],r["start"],r["end"])==(good,343,12,16)
    assert len(decide(bad,good,merge=False))==2
    assert len(decide(bad,good,mode="safe"))==2
    assert len(decide(bad,good,legacy=True))==2


@pytest.mark.parametrize("left,right",[
    ("Cỡ vừa?","Vâng, cỡ vừa!"),("Tôi đã mua hai món quà.","Tôi đã mua ba món quà."),
    ("Ta đã gặp cô Lan ở nhà.","Ta đã gặp cô An ở nhà."),
    ("Mình không biết","Mình không biết chuyện đó."),
    ("Còn 12 giây nữa.","Còn 13 giây nữa."),("Tôi muốn về nhà.","Tôi không muốn về nhà."),
    ("Tôi thích đi học.","Tôi ghét đi học."),("Vâng!","Vâng!")])
def test_do_not_collapse_replies(left,right):
    assert len(c.result(decide(left,right)))==2


def test_bad_accent_and_fragment():
    assert c.result(decide("Âm quá.","Ấm quá."))[0]["text"]=="Ấm quá."
    text="Những kẻ có liên hệ với hắn đang được giám sát để bắt giữ bất cứ lúc nào."
    assert [r["text"] for r in c.result(decide(text.replace("đang","đơng"),text))]==[text]
    text="Khả năng cao chính là chuyện về cặp sứ thần song sinh."
    assert [r["text"] for r in c.result(decide(text[13:],text))]==[text]


def test_review_both_sides():
    ds=decide("Cỡ vừa?","Vâng, cỡ vừa!")
    assert all(any("OCR-70" in f for f in d["flags"]) for d in ds)


def screenshot_rows():
    versions=[("Ngươi vô tơ","chưa","ơi"),("Người in","chứa","ơi"),
              ("Ngươi và tơ","chưa","ơi"),("Ngươi vô tơ","chứa","gì"),
              ("Ngươi và tgo","chưa","ơi")]
    times=[974.8,975.8,976.1,977.1,977.6,978.1]
    return [dict(cue(times[i],times[i+1],f"{a}, {b} đến cuối thì chưa thể biết {w} sẽ trở thành phi tần.",score),id=n)
            for i,((a,b,w),score,n) in enumerate(zip(versions,[.82,.78,.89,.74,.79],[486,488,489,491,492]))]


def test_five_readings_keep_earliest_and_require_review():
    rows=screenshot_rows()
    orig=deepcopy(rows)
    ds=c.analyze(rows,c.snapshot314())
    assert len(ds)==1
    d=ds[0]
    assert rows==orig==d["group"]
    assert d["best"]["text"]==rows[2]["text"]
    assert (d["best"]["start"],d["best"]["end"])==(974.8,978.1)
    assert d["best"]["source_ids"]==[486,488,489,491,492]
    assert d["proposed"]=="Ngươi và ta, chưa đến cuối thì chưa thể biết ai sẽ trở thành phi tần."
    assert d["flags"]


def test_mixed_speakers_and_locks_are_boundaries():
    rows=screenshot_rows()
    for kw in ({"speaker":"B"},{"anchor":[976.1,977.1]},{"bo_locked":True}):
        sample=deepcopy(rows)
        sample[2].update(kw)
        ds=c.analyze(sample,c.snapshot314())
        assert any([r["id"] for r in d["group"]]==[489] for d in ds)
