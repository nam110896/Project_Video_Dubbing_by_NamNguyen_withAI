import json
import os
from core import performance18 as perf
from app.main_window import Window,QApplication
from types import SimpleNamespace


def fixture_machine(tmp_path, monkeypatch):
    monkeypatch.setattr(perf,"FILE",tmp_path/"performance18.json")
    monkeypatch.setattr(perf,"memory",lambda:(16*perf.G,8*perf.G))
    monkeypatch.setattr(os,"cpu_count",lambda:8)


def test_comparison_same_sample(tmp_path,monkeypatch):
    fixture_machine(tmp_path,monkeypatch)
    perf.save("Low Memory",2)
    values=iter([(16*perf.G,8*perf.G)])
    monkeypatch.setattr(perf,"memory",lambda:next(values))
    result=perf.apply_comparison("Auto Optimize",2)
    assert result["before"]["mode"]=="Low Memory"
    assert result["after"]["selected"]=="Auto Optimize"
    assert result["after"]["mode"]=="Balanced"
    assert result["before"]["workers"]==2 and result["after"]["workers"]==3
    assert result["before"]["reserve_gib"]==1.5 and result["after"]["reserve_gib"]==3
    assert result["ram_available_bytes"]==8*perf.G
    assert perf.load()==("Auto Optimize",2)
    assert perf.last_comparison()==result


def test_comparison_no_ram_info(tmp_path,monkeypatch):
    fixture_machine(tmp_path,monkeypatch)
    monkeypatch.setattr(perf,"memory",lambda:(None,None))
    result=perf.apply_comparison("Custom",9)
    assert result["after"]["workers"]==1
    assert result["after"]["worker_cap"]==9
    assert perf.last_comparison()==result


def test_comparison_legacy_and_damaged(tmp_path,monkeypatch):
    fixture_machine(tmp_path,monkeypatch)
    perf.save("Balanced",2)
    assert perf.last_comparison() is None
    d=perf.apply_comparison("Low Memory",2)
    d["before"]["workers"]="bad"
    perf.save("Low Memory",2,d)
    assert perf.last_comparison() is None
    assert perf.load()==("Low Memory",2)


def test_gui_apply_and_reset(tmp_path,monkeypatch):
    fixture_machine(tmp_path,monkeypatch)
    app=QApplication.instance() or QApplication([])
    w=Window()
    t=w.properties
    assert t.limit.isHidden()
    assert t.compare_table.isHidden()
    old=w.studio.cfg()
    t.mode.setCurrentText("Custom")
    assert not t.limit.isHidden()
    assert "chưa được áp dụng" in t.policy_label.text()
    t.limit.setValue(1)
    t.apply_mode()
    assert "chưa được áp dụng" not in t.policy_label.text()
    saved=t.comparison
    assert saved["before"]["mode"]=="Balanced"
    assert saved["after"]["workers"]==1
    assert t.compare_table.item(3,1).text()=="3"
    assert t.compare_table.item(3,2).text()=="1"
    assert not t.compare_table.isHidden()
    assert w.studio.cfg()==old
    # Changes in free RAM update the estimate, not the recorded comparison.
    monkeypatch.setattr(perf,"memory",lambda:(16*perf.G,perf.G))
    t.update_policy()
    assert t.comparison==saved
    assert json.loads(t.report())["last_performance_comparison"]==saved
    t.reset_mode()
    assert t.limit.isHidden()
    assert t.comparison["before"]["mode"]=="Custom"
    assert t.comparison["after"]["mode"]=="Balanced"
    assert perf.last_comparison()==t.comparison
    assert w.studio.cfg()==old
    w.workspace.flush=lambda *_:True
    w.close()


def test_failed_save_keeps_previous(tmp_path,monkeypatch):
    fixture_machine(tmp_path,monkeypatch)
    old=perf.apply_comparison("Low Memory",2)
    app=QApplication.instance() or QApplication([])
    w=Window()
    t=w.properties
    assert t.comparison==old
    t.mode.setCurrentText("Balanced")
    def fail(*args,**kwargs):
        raise OSError("test disk")
    monkeypatch.setattr(perf,"save",fail)
    t.apply_mode()
    assert t.comparison==old
    assert perf.load()==("Low Memory",2)
    assert "Không lưu được" in t.notice.text()
    w.workspace.flush=lambda *_:True
    w.close()
