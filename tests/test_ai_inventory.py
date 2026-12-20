import hashlib
import pytest
from core import ai_inventory as inv, builtin_qwen as q
from core.video_reader import Job, Cancelled
from app import ai_manager as manager
from app.main_window import Window, QApplication
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QDialog, QComboBox, QPushButton


@pytest.fixture
def files(tmp_path, monkeypatch):
    data = b"GGUF data"
    folder = tmp_path / "Thư mục cài"
    folder.mkdir()
    monkeypatch.setattr(inv, "tags", lambda: None)
    monkeypatch.setattr(inv, "installed_ollama", lambda: None)
    monkeypatch.setattr(inv, "local_models", lambda: set())
    monkeypatch.setattr(q, "MODEL", tmp_path / "cache" / q.FILE)
    monkeypatch.setattr(inv.storage, "DEFAULT", q.MODEL)
    monkeypatch.setattr(q, "SIZE", len(data))
    monkeypatch.setattr(q, "SHA", hashlib.sha256(data).hexdigest())
    monkeypatch.setattr(q, "verified", None)
    return folder, data


def test_empty(files):
    folder, _ = files
    state = inv.discover([folder], Job())
    assert not inv.available(state) and not state["setup"] and not state["gguf"]
    assert inv.choose(state, "") == q.NAME


def test_offline_install(files):
    folder, data = files
    (folder / "OllamaSetup (1).exe").write_bytes(b"MZ")
    f = folder / "Qwen3-4B-Q4_K_M (1).gguf"
    f.write_bytes(data)
    state = inv.discover([folder], Job())
    assert state["setup"].name == "OllamaSetup (1).exe" and state["gguf"] == f
    inv.import_model(f, Job())
    state = inv.discover([folder], Job())
    assert state["installed"] and not state["gguf"] and f.read_bytes() == data
    assert inv.choose(state, "qwen3:4b") == q.NAME
    assert q.MODEL.read_bytes() == data


def test_bad(files):
    folder, data = files
    (folder / q.FILE).write_bytes(b"x" * len(data))
    state = inv.discover([folder], Job())
    assert not state["gguf"] and state["invalid"]
    with pytest.raises(ValueError):
        inv.import_model(folder / q.FILE, Job())


def test_both(files, monkeypatch):
    folder, data = files
    monkeypatch.setattr(inv, "tags", lambda: {"qwen3:8b"})
    state = inv.discover([folder], Job())
    assert inv.choose(state, q.NAME) == "qwen3:8b"
    q.MODEL.parent.mkdir()
    q.MODEL.write_bytes(data)
    state = inv.discover([folder], Job())
    assert inv.choose(state, "qwen3:8b") == "qwen3:8b"
    assert inv.choose(state, q.NAME) == q.NAME


def test_offline_ollama(files, monkeypatch):
    folder, _ = files
    monkeypatch.setattr(inv, "installed_ollama", lambda: folder / "ollama app.exe")
    monkeypatch.setattr(inv, "local_models", lambda: {"qwen3:4b"})
    state = inv.discover([folder], Job())
    assert not state["running"] and inv.choose(state, "") == "qwen3:4b"


def test_cancel(files):
    folder, _ = files
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        inv.discover([folder], j)


def test_picker(files, monkeypatch):
    folder, data = files
    cfg = QSettings(str(folder / "p.ini"), QSettings.IniFormat)
    monkeypatch.setattr(manager, "settings", lambda: cfg)
    monkeypatch.setattr(inv, "tags", lambda: {"qwen3:8b"})
    app = QApplication.instance() or QApplication([])
    w = Window()
    q.MODEL.parent.mkdir()
    q.MODEL.write_bytes(data)
    state = inv.discover([folder], Job())

    def choose(d):
        c = d.findChild(QComboBox)
        assert c.currentIndex() == 0
        c.setCurrentIndex(2)
        assert any(b.text() == "Dùng mặc định" for b in d.findChildren(QPushButton))
        return 2

    monkeypatch.setattr(QDialog, "exec", choose)
    monkeypatch.setattr(manager.ai, "check", lambda model, job: "ok")
    w.run = lambda fn, done: done(fn(Job()))
    w.info = lambda msg: None
    manager.manage(w.editor, state)
    assert cfg.value("Preferred") == "qwen3:8b" and manager.default_index() == 2
    w.close()
