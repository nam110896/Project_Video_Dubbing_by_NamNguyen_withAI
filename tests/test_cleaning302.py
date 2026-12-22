import copy,json,time
from pathlib import Path
import pytest
from core import cleaning302 as c
from core.subtitle_processor import cue
from core.subtitle_manager import transcript_txt


def rows(*texts):
    return [dict(cue(i*2,i*2+1,t,confidence=.95),id=i+1) for i,t in enumerate(texts)]


def test_pack():
    p=c.bundled()
    assert len(p["rules"])==860
    assert len({r["id"] for r in p["rules"]})==860
    trusted={r["id"]:r for r in p["rules"] if r["id"] in c.TRUSTED}
    assert len(trusted)==42
    for r in trusted.values():
        assert c.safe_rule(r,trusted)
        assert r["matched"]==r["candidates"] and not r["different"]
        original=rows(r["old"],r["old"].upper(),"X"+r["old"]+"X")
        d=c.analyze(original,c.snapshot())
        assert d[0]["best"]["text"]==r["new"],r
        assert d[1]["best"]["text"]==r["new"].upper(),r
        assert d[2]["best"]["text"]=="X"+r["old"]+"X",r


def test_protection_and_times():
    original=rows(" Hắn đã uông thuốc. ","Ừ","13%","...","AI","Hello","muôn đời","Một thây người","Thật khôn ngoan.","Bệnh có thể lây.","Con sông này.","Thuộc về nàng.","Người câm.","Hôm nay nghỉ lễ.","Hãy ở yên đây.","我爱你","こんにちは","안녕하세요","VÂN ĐỀ","Uông đại nhân")
    cfg=c.snapshot(names="Uông = Uông đại nhân")
    got=c.result(c.analyze(original,cfg))
    assert len(got)==len(original)
    assert got[0]["text"]=="Hắn đã uống thuốc."
    assert got[-2]["text"]=="VẤN ĐỀ"
    for old,new in zip(original[1:-2],got[1:-2]):assert old==new,(old,new)
    assert got[-1]==original[-1]
    assert [(r["id"],r["start"],r["end"],r["speaker"]) for r in got]==[(r["id"],r["start"],r["end"],r["speaker"]) for r in original]
    assert c.result(c.analyze(got,cfg))==got


def test_duplicates_noise_flags():
    r=rows("Mừng con đã về.","Mừng con đã về.","Ta không muốn giết hắn.","Ta muốn giết hắn.","Hôm nay chúng ta","Hôm nay chúng ta phải vào cung.","4 L L ˆ","https://example.com","100","uông")
    cfg=c.snapshot()
    ds=c.analyze(r,cfg)
    assert len(c.result(ds))==len(r)
    assert any("P015" in x for x in ds[1]["flags"])
    assert not any("P016" in x for x in ds[3]["flags"])
    assert any("P017" in x for x in ds[5]["flags"])
    assert all(ds[i]["flags"] for i in (6,7,8))
    assert c.result(c.analyze(r,c.snapshot("safe")))[-1]["text"]=="uông"


def test_empty_time_ai_guard():
    r=rows("Hắn đã uông thuốc.","Không được giết hắn.","Ừ","")
    d=c.analyze(r,c.snapshot())
    assert d[-1]["best"] is None
    r=r[:-1]
    with pytest.raises(ValueError,match="Timeline"):c.analyze(list(reversed(r)),c.snapshot())
    groups=[([r[0]],dict(r[0],text="Hắn đã uống thuốc.",start=100)),([r[1]],dict(r[1],text="Được giết hắn.")),([r[2]],None)]
    got=[b for _,b in c.guard_ai(r,groups,c.snapshot())]
    assert got[0]["text"]=="Hắn đã uống thuốc." and got[0]["start"]==0
    assert [x["text"] for x in got[1:]]==[x["text"] for x in r[1:]]
    assert all(x.get("cleaning_ai_flag") for x in got[1:])


def test_learn(tmp_path):
    b=rows("Hắn đã nghé thuốc.")
    a=rows("Hắn đã nghe thuốc.")
    assert c.learned(b,a,"filmA",tmp_path)==1
    assert c.learned(b,a,"filmA",tmp_path)==0
    p=c.read_pack(tmp_path);rid=p["pending"][0]["id"]
    cfg=c.snapshot(root=tmp_path)
    assert c.result(c.analyze(b,cfg))==b
    with pytest.raises(ValueError):c.approve_candidate(rid,tmp_path,True)
    assert c.learned(b,a,"filmB",tmp_path)==1
    c.approve_candidate(rid,tmp_path,True)
    assert c.result(c.analyze(b,c.snapshot(root=tmp_path)))[0]["text"]==a[0]["text"]
    assert c.result(c.analyze(b,cfg))==b # snapshot unchanged
    assert (tmp_path/"Backups").is_dir()
    c.restore_pack(tmp_path)
    assert c.read_pack(tmp_path)["pending"]


def test_import_untrusted(tmp_path):
    p=c.bundled()
    r=next(r for r in p["rules"] if r["id"]=="P023")
    r["new"]="giết"
    p["rules"].append(dict(id="P9999",action="AUTO_FIX",kind="REGEX",old=None,new="",pattern="(a+)+$"))
    c.save_pack(p,tmp_path)
    ds=c.analyze(rows("uông","a"*1000+"!"),c.snapshot(root=tmp_path))
    assert ds[0]["best"]["text"]=="uông"
    assert ds[1]["best"]["text"]=="a"*1000+"!"


def test_reports(tmp_path):
    r=rows("uông thuốc","Ừ","muôn đời")
    cfg=c.snapshot()
    c.report(tmp_path,"ocr",c.analyze(r,cfg),cfg)
    data=json.loads((tmp_path/"Cleaning/ocr-report.json").read_text())
    assert data["total"]==3 and data["changed"]==1
    assert (tmp_path/"Cleaning/ocr-original.txt").exists()
    assert len(list((tmp_path/"Cleaning").glob("rules-*.json")))==1


def test_20k():
    r=rows(*(["Hắn đã uông thuốc.","Hãy ở yên đây.","Ừ","Ta không muốn giết hắn."]*5000))
    start=time.monotonic()
    got=c.result(c.analyze(r,c.snapshot()))
    print("20k elapsed",time.monotonic()-start)
    assert len(got)==len(r)


def test_strict_import(tmp_path):
    p=tmp_path/"a.txt"
    transcript_txt(p,rows("Xin chào\nBạn khỏe không?","Ừ"))
    assert c.read_learning_transcript(p)[0]["text"]=="Xin chào\nBạn khỏe không?"
    p.write_text(p.read_text().replace("\n\n2\n","\n\n1\n"),encoding="utf8")
    with pytest.raises(ValueError,match="ID trùng"):c.read_learning_transcript(p)


def test_gui(tmp_path,clip,monkeypatch):
    from app.main_window import QApplication
    from app.review33 import Details
    from app.cleaning302_ui import Dictionary
    from app import workspace
    from test_process15 import open_film
    from PySide6.QtCore import QItemSelectionModel
    app=QApplication.instance() or QApplication([])
    monkeypatch.setattr(workspace,"DATA",tmp_path/"app")
    w=open_film(app,clip,tmp_path)
    w.editor.fill(rows("Hắn đã uông thuốc.","Hãy ở yên đây.","I love you"))
    original=w.editor.rows()
    cfg=c.snapshot()
    dec=c.analyze(original,cfg)
    d=Details(w.editor,original,[(x["group"],x["best"]) for x in dec],cleaning=dec,cleaning_cfg=cfg)
    assert d.table.columnCount()==8
    d.filter302.setCurrentIndex(2)
    assert not d.table.isRowHidden(1)
    d.filter302.setCurrentIndex(0)
    d.finish()
    assert d.result() and w.editor.rows()[0]["text"]=="Hắn đã uống thuốc."
    assert w.editor.rows()[1]["text"]=="Hãy ở yên đây."
    dic=Dictionary(w)
    assert dic.table.rowCount()>=860
    dic.search.setText("P023")
    assert dic.table.rowCount()==1
    dic.accept()
    w.close()
