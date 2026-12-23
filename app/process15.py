"""Per-film journal. Only a whitelisted action and non-secret project data go on disk."""

import uuid, re, json, time, logging
from pathlib import Path
from .workspace import put, read
from .widgets import btn, QComboBox
from core import feedback14

TITLES = dict(
    voice="Tạo giọng",
    mp4="Tạo thẳng MP4",
    process="PROCESS TO MP4",
    auto="Auto Process",
    auto_voice="Auto • tạo giọng và xuất",
    ocr="Quét phụ đề",
    deep="Quét chuyên sâu",
    review="AI duyệt",
    translate="Dịch",
    lab="Translation Lab",
    gpt="GPT duyệt",
    check="Đối chiếu",
    clean302="Thanh lọc V2",
    mix="Nghe bản trộn",
    timing="Căn thời gian",
    export="Xuất",
    trim="Cắt video",
    merge="Ghép video",
    extract="Lấy phụ đề",
    analyze="Phân tích vùng",
)
VOICE = {"voice", "mp4", "process", "auto_voice"}


def install(m):
    m.resume_button = btn("Tiếp tục", lambda: resume(m), True)
    m.discard_button = btn("Hủy", lambda: discard(m))
    m.discard_button.setObjectName("wipe")
    m.queue = QComboBox()
    m.queue.setMaximumWidth(340)
    m.queue.setMinimumWidth(245)
    m.queue.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    m.retry_once = None
    m.restarting = None
    m.discarding = False
    from PySide6.QtWidgets import QPushButton

    m.secondary_resume = [
        x
        for x in m.findChildren(QPushButton)
        if x.text() in ("Tiếp tục tạo giọng", "Tiếp tục bản quét")
    ]
    m.catalog = []
    for x in (m.queue, m.resume_button, m.discard_button):
        x.hide()
    for w in [m.studio.backend, *m.studio.voices.values()]:
        w.currentTextChanged.connect(lambda *_: prefer(m))


def marker(m):
    return m.workspace.home / "voice_pending.json"


def identity(cfg):
    return cfg["backend"], cfg["voices"]["A"]


def records(m):
    home = m.workspace.home
    for p in [marker(m), *home.glob("pending_*.json")]:
        if not p.is_file():
            continue
        try:
            data = read(p)
            if data["video"] != (m.video or {}).get("path"):
                continue
            if data["mode"] not in TITLES:
                continue
            yield p, data
        except (KeyError, TypeError, ValueError, OSError):
            logging.warning("Unreadable pending job")


def prefer(m):
    if m.worker or not m.catalog:
        return
    key = (m.studio.backend.currentText(), m.studio.voices["A"].currentText())
    for i, (mode, pair) in enumerate(m.catalog):
        if mode in VOICE and pair == key:
            m.queue.setCurrentIndex(i)
            return
    m.queue.setCurrentIndex(0)


def refresh(m, selected=None):
    if m.worker:
        return
    for x in m.secondary_resume:
        x.show()
    m.catalog = []
    m.queue.clear()
    if m.retry_once:
        m.queue.addItem("Thử lại bước vừa dừng", "once")
        m.catalog.append(("once", None))
    for path, d in sorted(
        records(m), key=lambda x: x[1].get("started", 0), reverse=True
    ):
        mode = d["mode"]
        cfg = d.get("cfg")
        pair = identity(cfg) if cfg else None
        name = TITLES[mode]
        if pair:
            name += " • " + pair[1]
            if cfg.get("rate", 1) != 1:
                name += f" • {cfg['rate']}×"
        if mode == "export":
            name += " " + d["args"]["kind"].upper()
        if d.get("uid"):
            try:
                info = json.loads(
                    (path.parent / ("work_" + d["uid"]) / "progress.json").read_text(
                        "utf8"
                    )
                )
                if isinstance(info.get("percent"), int):
                    name += " • " + str(info["percent"]) + "%"
            except (OSError, ValueError):
                pass
        if d.get("mode") in ("ocr","auto","deep") and re.fullmatch("[0-9a-f]{32}",d.get("uid","")):
            try:
                marker=json.loads((path.parent/("work_"+d["uid"])/"scan.json").read_text("utf8"))
                pct=round(100*marker["next_sample"]/marker["fps"]/marker["duration"])
                if pct<100:name=TITLES[mode]+f" • OCR {pct}%"
            except (ValueError,OSError,KeyError,TypeError,ZeroDivisionError):pass
        if d.get("started"):
            name += " • " + time.strftime("%H:%M:%S", time.localtime(d["started"]))
        m.queue.addItem(name, str(path))
        m.catalog.append((mode, pair))
        from PySide6.QtCore import Qt

        m.queue.setItemData(m.queue.count() - 1, name, Qt.ToolTipRole)
    if not m.retry_once:
        prefer(m)
    if selected and (i := m.queue.findData(str(selected))) >= 0:
        m.queue.setCurrentIndex(i)
    for w in (m.queue, m.resume_button, m.discard_button):
        w.setVisible(bool(m.catalog))
    m.discard_button.setEnabled(True)
    m.queue.setToolTip("Chọn lượt đang dở. Hủy chỉ bỏ lượt đã chọn.")


def begin(m, mode, args, rows=None, cfg=None, tasks=()):
    if not m.workspace.flush(True):
        raise ValueError("Chưa lưu được dự án. Kiểm tra ổ đĩa và quyền ghi.")
    path = m.restarting
    if path is None:
        path = (
            marker(m)
            if mode in VOICE and not marker(m).exists()
            else m.workspace.home / ("pending_" + uuid.uuid4().hex + ".json")
        )
    old = read(path, {})
    data = dict(
        video=(m.video or {}).get("path"),
        mode=mode,
        args=args,
        uid=old.get("uid", uuid.uuid4().hex),
        started=old.get("started", time.time()),
        settings=m.workspace.snapshot(),
        name=m.output.name.text(),
        names=m.editor.names,
        extend=m.editor.extend.isChecked(),
        delogo=m.output.delogo.isChecked(),
        track=m.output.tracks.currentData(),
        rows=m.editor.rows() if rows is None else rows,
        cfg=cfg,
        files=sorted({t[0].name for t in tasks} | set(args.get("cache", []))),
    )
    if mode == "lab":
        data["source"] = m.lab.raw()
    (path.parent/("work_"+data["uid"])).mkdir(exist_ok=True)
    put(path, data)
    return path


def directory(path):
    uid = read(path, {}).get("uid", "")
    if re.fullmatch("[a-f0-9]{32}", uid):
        return path.parent / ("work_" + uid)


def clear(path):
    if not path or not path.exists():
        return
    work = directory(path)
    path.unlink(missing_ok=True)
    if (
        work
        and work.is_dir()
        and not work.is_symlink()
        and not getattr(work, "is_junction", lambda: False)()
    ):
        try:
            for f in work.iterdir():
                if re.fullmatch(
                    r"(?:[a-f0-9]{64}(?:\.\d+)?|ocr-[a-f0-9]{64}|track|progress|scan)\.(?:json|mp4|srt)",
                    f.name,
                ):
                    f.unlink(missing_ok=True)
            work.rmdir()
        except OSError:
            logging.warning("Temporary job files retained")


def discard(m):
    if m.worker:
        if not getattr(m.worker, "record", None):
            return
        which = m.worker.record
    else:
        which = m.queue.currentData()
    if not which:
        return
    if not m.ask(
        "Hủy lượt xử lý này và bỏ mốc tiếp tục? Các lượt khác, lời thoại, tệp gốc và bản xuất vẫn được giữ."
    ):
        return
    if isinstance(which, Path) and (not m.worker or m.worker.record != which):
        return
    if m.worker:
        if m.worker.record != which:
            return
        m.discarding = True
        m.cancel()
    else:
        if which == "once":
            m.retry_once = None
        else:
            clear(Path(which))
        refresh(m)
        m.status.setText("Đã hủy lượt đã chọn.")


def running(m, w, path):
    w.record = path
    w.job.project_root=m.workspace.portable
    w.job.checkpoint = directory(path) if path else None
    if w.job.checkpoint:
        w.job.checkpoint.mkdir(parents=True, exist_ok=True)
    for x in m.secondary_resume:
        x.hide()
    m.queue.hide()
    m.resume_button.hide()
    m.discard_button.setVisible(bool(path))
    m.discard_button.setEnabled(True)
    m.discarding = False
    m.retry_once = None


def finish(m, w):
    p = w.record
    if m.discarding:
        clear(p)
        m.discarding = False
        m.status.setText("Đã hủy lượt xử lý. Các lượt khác vẫn được giữ.")
    elif w.error:
        if not p and not getattr(w, "no_retry", False):
            m.retry_once = (w.fn, m.done)
        if p:
            m.workspace.flush(True)
            if getattr(w.job, "checkpoint", None):
                try:
                    put(
                        w.job.checkpoint / "progress.json",
                        dict(step=feedback14.clean(w.step), percent=w.fraction),
                    )
                except OSError:
                    pass

    refresh(m, p)


def resume(m, chosen=None):
    if m.worker:
        return
    value = chosen or m.queue.currentData()
    if not value:
        return
    if value == "once":
        if m.retry_once:
            m.run(*m.retry_once)
        return
    p = Path(value)
    d = read(p, {})
    if (
        p.parent != m.workspace.home
        or d.get("video") != (m.video or {}).get("path")
        or not d.get("mode")
    ):
        raise ValueError("Mở lại đúng video của lượt đã lưu.")
    mode = d["mode"]
    if mode in VOICE:
        from .resume13 import resume as voice

        return voice(m, p)
    a = d["args"]
    if mode not in ("trim", "merge", "lab"):
        current = m.editor.rows()
        if current != d["rows"]:
            if not m.ask(
                "Khôi phục bảng lúc tạm dừng? Có thể Hoàn tác để lấy lại bảng hiện tại."
            ):
                return
            m.editor.fill(d["rows"])
            m.editor.snapshot = current
            m.editor.undo_button.setEnabled(True)
    if mode in (
        "ocr",
        "auto",
        "deep",
        "extract",
        "analyze",
        "lab",
        "translate",
        "review",
        "check",
        "clean302",
        "gpt",
    ):
        folder = m.output.path.text()
        m.workspace.apply(d["settings"])
        m.output.path.setText(folder)
        m.editor.names = d["names"]
        if mode == "auto":
            m.output.name.setText(d["name"])
            m.editor.extend.setChecked(d["extend"])
            m.output.delogo.setChecked(d["delogo"])
    if mode in ("export", "mix", "timing"):
        m.mixer.restore(d["settings"]["base"]["mix"])
        m.editor.extend.setChecked(d["extend"])
        m.output.delogo.setChecked(d["delogo"])
        m.output.quality.setCurrentIndex(d["settings"]["quality"])
        m.output.fast.setChecked(d["settings"]["fast"])
        m.output.restore_mp4_mode(d["settings"])
        if d["settings"]["tts"] != m.studio.cfg():
            m.studio.restore(d["settings"]["tts"])
        m.output.refresh_tracks(d["track"])
        if not d["track"]:
            m.output.tracks.setCurrentIndex(0)
    from . import studio21, ai_manager

    m.restarting = p
    try:
        if mode == "ocr":
            m.ocr.go(True)
        elif mode == "auto":
            m.auto_process()
        elif mode == "deep":
            studio21.scan(m)
        elif mode == "export":
            m.export(a["kind"])
        elif mode == "timing":
            m.retime()
        elif mode == "mix":
            m.preview_mix()
        elif mode == "review":
            ai_manager.review_saved(m.editor, **a)
        elif mode == "translate":
            m.editor.translation_index = a["idx"]
            if "dest" in a:
                m.editor.last310=a
                m.editor.translate(a["language"])
            else:m.editor.translate(a["language"])
        elif mode == "check":
            m.editor.review()
        elif mode == "clean302":
            from .cleaning302_ui import execute_preview
            execute_preview(m.editor, **a)
        elif mode == "gpt":
            m.editor.gpt()
        elif mode == "lab":
            if m.lab.raw() != d["source"]:
                if not m.ask("Khôi phục bản nguồn của lượt dịch đang dở?"):
                    return
                m.lab.set_text(d["source"])
            m.lab.translate(a["mode"], a["only"])
        elif mode == "extract":
            m.ocr.tracks.setCurrentIndex(m.ocr.tracks.findData(a["idx"]))
            m.ocr.extract_track()
        elif mode == "analyze":
            m.ocr.analyze()
        elif mode == "trim":
            m.cutter.execute(**a)
        elif mode == "merge":
            m.merger.execute(a["args"])
    finally:
        m.restarting = None
