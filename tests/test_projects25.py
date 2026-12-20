import json
import shutil
from pathlib import Path
import pytest

from app import workspace, process15, project16
from app.main_window import QApplication, Window
from core import projects25
from core.subtitle_processor import cue
from core.video_reader import Job, probe
from test_process15 import wait


def test_legacy_migration_reopen(tmp_path, clip, monkeypatch):
    monkeypatch.setattr(workspace,"DATA",tmp_path/"AppData")
    app=QApplication.instance() or QApplication([])
    movie=tmp_path/"Phim A.mp4"
    shutil.copy2(clip["path"],movie)
    v=probe(movie,Job())
    root=tmp_path/"AppData"/"Studio21"
    legacy=projects25.old_home(root,v)
    # Generate real project settings in old layout.
    real=projects25.local_home
    monkeypatch.setattr(projects25,"local_home",lambda *args: legacy)
    w=Window()
    w.ask=lambda *_: True
    errors=[]
    w.alert=errors.append
    w.load(movie)
    wait(app,w)
    assert w.workspace.home==legacy
    w.editor.fill([dict(cue(1,2,"Lời thoại cũ"),id=1)])
    w.ocr.fps.setCurrentText("5")
    w.output.path.setText(str(tmp_path/"export"))
    w.output.mp4_mode.setCurrentIndex(1)
    assert w.workspace.flush(True)
    pending=process15.begin(w,"ocr",{})
    checkpoint=process15.directory(pending)/"progress.json"
    checkpoint.write_text(json.dumps({"percent":40}),"utf8")
    w.close()
    monkeypatch.setattr(projects25,"local_home",real)
    w=Window()
    w.ask=lambda *_: True
    w.alert=errors.append
    assert w.workspace.known.count()==1
    # Open source again, migrate state, preserve pending record.
    w.load(movie)
    wait(app,w)
    home=root/"Projects"/"project-Phim A"
    assert not legacy.exists()
    assert w.workspace.home==home
    assert w.project_location.text()==str(home)
    assert w.editor.rows()[0]["text"]=="Lời thoại cũ"
    assert w.output.mp4_mode.currentIndex()==1
    assert w.ocr.fps.currentText()=="5"
    assert w.output.path.text()==str(tmp_path/"export")
    assert (home/checkpoint.relative_to(legacy)).read_text()=="{\"percent\": 40}"
    assert w.catalog and "40%" in w.queue.currentText()
    assert w.workspace.known.count()==1
    w.close()
    w=Window()
    w.ask=lambda *_: True
    w.alert=errors.append
    w.workspace.known.setCurrentIndex(w.workspace.known.findData(str(home)))
    project16.open_selected(w)
    wait(app,w)
    assert w.workspace.home==home and w.editor.rows()[0]["text"]=="Lời thoại cũ"
    assert w.catalog
    w.close()
    assert movie.exists() and not errors


def test_named_collision(tmp_path):
    root=tmp_path/"Studio21"
    v1=dict(path=str(tmp_path/"one"/"phim.mp4"),key="a")
    v2=dict(path=str(tmp_path/"two"/"phim.mp4"),key="b")
    p1=projects25.local_home(root,v1)
    p2=projects25.local_home(root,v2)
    assert p1.name=="project-phim"
    assert p2.name=="project-phim (2)"
    assert projects25.local_home(root,v1)==p1
    assert projects25.local_home(root,v2)==p2
    assert projects25.local_ref(root,p2)[1]==v2
    with pytest.raises(ValueError):
        projects25.local_home(root,v2,p1)


def test_migration_failure_safe(tmp_path,monkeypatch):
    v=dict(path=str(tmp_path/"film.mp4"),key="test")
    root=tmp_path/"Studio21"
    old=projects25.old_home(root,v)
    old.mkdir(parents=True)
    (old/"project.json").write_text(json.dumps({"video":v}),"utf8")
    (old/"transcript.json").write_text("preserve", "utf8")
    def fail(*a,**kw):
        raise PermissionError("in use")
    monkeypatch.setattr(Path,"rename",fail)
    with pytest.raises(PermissionError):
        projects25.local_home(root,v)
    assert (old/"transcript.json").read_text()=="preserve"
    assert not list((root/"Projects").iterdir())

def test_inventory_named_project(tmp_path, monkeypatch):
    from core import local229 as store
    monkeypatch.setattr(store,"DATA",tmp_path)
    movie=tmp_path/"source.mp4"
    movie.write_bytes(b"source")
    store.remember(movie)
    v=dict(path=str(movie),key="original")
    home=projects25.local_home(tmp_path/"Studio21",v)
    transcript=home/"transcript.json"
    transcript.write_text('{"rows":[]}',"utf8")
    plan=store.inventory()
    assert home/"project.json" in plan and transcript in plan
    assert movie not in plan
    assert movie.exists()


def test_settings_project_list_visible(tmp_path, monkeypatch):
    monkeypatch.setattr(workspace,"DATA",tmp_path/"Data")
    app=QApplication.instance() or QApplication([])
    w=Window()
    w.show()
    w.tabs.setCurrentIndex(8)
    app.processEvents()
    assert w.workspace.known.isVisible() and w.project_location.isVisible()
    assert (tmp_path/"Data"/"Studio21"/"Projects").is_dir()
    w.close()
