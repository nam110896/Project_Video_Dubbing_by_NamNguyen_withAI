"""A pending job owns its source rows and references atomically committed WAVs."""

from .workspace import read
from tts.tts_cache import plan
from core.subtitle_manager import validate


def start(m, rows, cfg, tasks, mode, args=None):
    from . import process15

    m.pending_voice = process15.begin(m, mode, args or {}, rows, cfg, tasks)


def resume(m, p=None):
    from . import process15

    v = m.require()
    if p is None:
        match = [
            (d.get("started", 0), path)
            for path, d in process15.records(m)
            if d["mode"] in process15.VOICE
            and process15.identity(d["cfg"]) == process15.identity(m.studio.cfg())
        ]
        if match:
            p = max(match)[1]
    saved = read(p, {}) if p else {}
    rows = m.editor.rows()
    mode = saved.get("mode", "voice")
    cfg = m.studio.cfg()
    restore = False
    if saved and saved["rows"] == rows:
        cfg = saved["cfg"]
        restore = True
    elif saved:
        restore = m.ask(
            "Dữ liệu đã thay đổi. Khôi phục bảng và cài đặt giọng lúc dừng? Chọn Không để giữ bảng hiện tại và quay lại."
        )
        if restore:
            rows, cfg = saved["rows"], saved["cfg"]
        else:
            return
    validate(rows, v["duration"], None if getattr(m, "route301", "") == "mp4" else m.ocr.conf.value())

    voice_dir=m.workspace.voice_dir()
    def scan(j):
        return plan(rows, cfg,voice_dir, job=j)

    def ready(result):
        tasks, q = result
        target = {
            "voice": "Tạo bản đọc",
            "process": "PROCESS TO MP4",
            "mp4": "Tạo thẳng MP4",
            "auto_voice": "Auto • tạo giọng và xuất MP4",
        }.get(mode, "Tạo bản đọc")
        msg = (
            f"{cfg['backend']} • {cfg['voices']['A']} • {q['ready']}/{len(rows)} dòng có sẵn.\n"
            f"Cần {q['requests']} lượt tạo câu riêng biệt. Sau đó sẽ căn và ghép lại âm thanh.\n"
            f"Tiếp tục • {target}?"
        )
        m.status.setText(msg.splitlines()[0])
        if not m.ask(msg):
            return
        if restore:
            if m.editor.rows() != rows:
                m.editor.snapshot = m.editor.rows()
                m.editor.fill(rows)
                m.editor.undo_button.setEnabled(True)
            m.studio.restore(cfg)
            if "settings" in saved and mode != "voice":
                settings = saved["settings"]
                m.mixer.restore(settings["base"]["mix"])
                m.encode.restore(settings["encode"])
                m.pause.setValue(settings["pause"])
                m.loud.setChecked(settings["loud"])
                m.output.delogo.setChecked(saved["delogo"])
                m.output.quality.setCurrentIndex(settings["quality"])
                m.output.fast.setChecked(settings["fast"])
                m.output.restore_mp4_mode(settings)
                m.editor.extend.setChecked(saved["extend"])
                if mode == "process":
                    m.options.restore(settings["steps"])
        m.restarting = p
        try:
            if mode == "process":
                from .studio21 import process

                process(m, prepared=(rows, cfg, result))
            else:
                m.generate(
                    False,
                    direct_mp4=mode in ("mp4", "auto_voice"),
                    auto_voice=mode == "auto_voice",
                    delivery=saved.get("args", {}).get("delivery"),
                    prepared=(rows, cfg, result),
                )
        finally:
            m.restarting = None

    m.run(scan, ready, no_retry=bool(p))
