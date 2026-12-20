import json
import time
from core import properties17 as p


def test_monitor(tmp_path, monkeypatch):
    monkeypatch.setattr(p,"ram_process",lambda:(16*p.GB,6*p.GB,2*p.GB))
    times=iter([(100,50),(200,80)])
    monkeypatch.setattr(p,"cpu_times",lambda:next(times))
    monkeypatch.setattr(p,"nvidia",lambda:[])
    m=p.Monitor()
    assert m.sample({"Project":tmp_path})["system_cpu_pct"] is None
    result=m.sample({"Project":tmp_path})
    assert result["system_cpu_pct"]==70
    assert result["app_ram_bytes"]==2*p.GB
    assert result["disks"]["Project"]["free_bytes"]>0
    assert str(tmp_path) not in json.dumps(result)


def test_nvidia_missing_and_partial(monkeypatch):
    monkeypatch.setattr(p.shutil,"which",lambda _: "nvidia-smi")
    monkeypatch.setattr(p,"command",lambda *args: "RTX 4090, 555, 24564, 1024, 30, N/A")
    assert p.nvidia()[0]["temperature_c"] is None
    assert p.nvidia()[0]["utilization_pct"]==30
    monkeypatch.setattr(p,"command",lambda *args: "")
    assert p.nvidia()==[]


def test_locals_only():
    rec=p.recommendation({"onnx_providers":["CUDAExecutionProvider"]},
                         {"nvidia":[{}]}, {"backend":"VieNeu-TTS","nano_steps":16})
    assert any("CPUExecutionProvider" in x for x in rec)
    assert any("8 bước" in x for x in rec)


def test_gui_property(tmp_path,monkeypatch):
    from app.main_window import Window,QApplication
    from app.property_tab import lock_tabs
    app=QApplication.instance() or QApplication([])
    monkeypatch.setattr(p,"inventory",lambda: {"cpu":[{"name":"Sample CPU"}],"onnx_providers":["CPUExecutionProvider"]})
    monkeypatch.setattr(p,"nvidia",lambda:[])
    w=Window()
    w.show()
    w.tabs.setCurrentIndex(w.property_index)
    assert w.tabs.tabText(w.property_index)=="Property"
    w.properties.refresh()
    until=time.monotonic()+4
    while (w.properties.detail is None or not w.properties.live) and time.monotonic()<until:
        app.processEvents()
        time.sleep(.03)
    assert w.properties.live
    assert w.properties.detail["cpu"][0]["name"]=="Sample CPU"
    w.studio.key.setText("PRIVATE_TOKEN")
    w.studio.dictionary.setPlainText("PRIVATE_DIALOGUE")
    w.output.path.setText(str(tmp_path))
    raw=w.properties.report()
    assert "PRIVATE_" not in raw and str(tmp_path) not in raw
    assert json.loads(raw)["app_version"]==p.VERSION
    w.tabs.setCurrentIndex(3)
    lock_tabs(w,True)
    assert w.tabs.isTabEnabled(w.property_index)
    assert not w.tabs.widget(3).isEnabled()
    assert not w.tabs.isTabEnabled(1)
    w.tabs.setCurrentIndex(w.property_index)
    assert w.properties.isEnabled()
    lock_tabs(w,False)
    assert w.tabs.widget(3).isEnabled() and w.tabs.isTabEnabled(1)
    w.close()


def test_real_piper_benchmark():
    from core.video_reader import Job
    from config.settings import VOICE
    result=p.benchmark({"backend":"Piper","voice":VOICE,"rate":1,"nano_steps":16},Job())
    assert result["audio_seconds"]>0 and result["synthesis_seconds"]>0
    assert result["sentences"]==3 and result["workers"]==1
