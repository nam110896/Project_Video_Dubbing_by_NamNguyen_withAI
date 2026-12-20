import pytest
from core import link28 as drive
from core.video_reader import Job
from app.main_window import Window,QApplication
from app import tools229

LINK="https://drive.google.com/drive/u/0/folders/folder_ID-0123?usp=sharing"

def test_google_limit():
    msg=drive.diagnosis("403: rate_limit_exceeded token=private","config")
    assert "rate_limit_exceeded" in msg and "private" not in msg and "dung lượng" not in msg
    assert "trùng" in drive.diagnosis("immutable","copyto") or "cùng tên" in drive.diagnosis("immutable","copyto")
    assert "403" in drive.diagnosis("403","lsjson")
    assert "đăng nhập" in drive.diagnosis("invalid_grant","about").lower()

def test_no_overwrite(tmp_path,monkeypatch):
    monkeypatch.setattr(drive,'DATA',tmp_path)
    cfg=tmp_path/'Drive28'/'rclone.conf';cfg.parent.mkdir();cfg.write_text("old")
    def fail(exe,args,j,timeout,*,config):
        assert config!=cfg
        if args[0]=='config':config.write_text("partial")
        else:raise ValueError("403")
    monkeypatch.setattr(drive,'run',fail)
    with pytest.raises(ValueError):drive.login("rclone",Job())
    assert cfg.read_text()=="old"
    assert list(cfg.parent.iterdir())==[cfg]

def test_browser(tmp_path,monkeypatch):
    p=tmp_path/'Phim A.mp4';p.write_bytes(b'video')
    assert drive.browser_target(LINK,str(p))==(LINK,p)
    for bad in [LINK.replace('drive.google.com','evil.test'),LINK.replace('folder_ID','lư'),"file:///local"]:
        with pytest.raises(ValueError):drive.browser_target(bad,str(p))
    with pytest.raises(ValueError):drive.browser_target(LINK,str(tmp_path/'missing.mp4'))
    a=QApplication.instance() or QApplication([])
    w=Window();c=w.cloud
    calls=[]
    monkeypatch.setattr(tools229.QDesktopServices,"openUrl",lambda u:calls.append(u.toString()) or True)
    monkeypatch.setattr(c,"reveal",calls.append)
    c.pref.remove('tool28');c.link.setText(LINK);c.mp4.setText(str(p))
    w.ask=lambda *_:True
    c.direct("upload")
    assert calls==[LINK,p] and "Chưa tải lên" in c.note.text() and p.read_bytes()==b'video'
    assert not w.worker
    w.close()
