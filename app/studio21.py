from .widgets import *
from .lab_tab import Lab
from .workspace import Workspace
from .merger import Merger, Encoding
from .subtitle_ocr_tab import frequency
from core import deep, media21, lab
from tts.voice_manager import generate


def install(m):
    m.lab = Lab(m)
    m.merger = Merger(m)
    m.encode = Encoding(m)
    m.output.box.insertWidget(m.output.box.count() - 1, m.encode)
    m.pause = number(0, 2, 0, 0.05)
    m.studio.form(("Nghỉ cuối câu • PROCESS TO MP4 (giây)", m.pause))
    m.loud = QCheckBox("PROCESS TO MP4 • Chuẩn hóa loudness −16 LUFS")
    m.mixer.box.insertWidget(2, m.loud)
    m.peak = QProgressBar()
    m.peak.setValue(0)
    m.peak.setFormat("Đỉnh bản trộn sau khi xử lý • %p%")
    m.mixer.box.insertWidget(3, m.peak)
    m.editor.box.insertWidget(1, btn("Tiếp tục tạo giọng", m.resume_voice, True))
    m.editor.box.insertWidget(1, btn("PROCESS TO MP4", lambda: process(m), True))
    m.deep_model = combo([lab.q.NAME])
    m.deep_model.setEditable(True)
    m.deep_last = None
    block = QWidget()
    layout = QVBoxLayout(block)
    row(
        layout,
        m.deep_model,
        btn("Dò model", m.lab.detect),
        btn("PROCESS PHỤ ĐỀ CHUYÊN SÂU", lambda: scan(m), True),
    )
    row(
        layout,
        btn("Send to Editor", lambda: send(m)),
        btn("Mở Raw / Cleaned / Final", lambda: open_files(m)),
    )
    m.ocr.box.insertWidget(m.ocr.box.count() - 1, block)
    from .options22 import Settings, Audition

    m.options = Settings(m)
    m.audition = Audition(m)
    m.editor.box.insertWidget(
        2, btn("Cập nhật lời thoại không ID", m.editor.paste_text)
    )
    m.workspace = Workspace(m)
    m.workspace.setParent(m)
    m.workspace.hide()
    for name, page in [
        ("AI Translation Lab", m.lab),
        ("Video Merger", m.merger),
        ("Cài đặt", m.options),
        ("Thử giọng", m.audition),
    ]:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(page)
        m.tabs.addTab(scroll, name)
    m.tabs.setUsesScrollButtons(True)
    m.tabs.currentChanged.connect(lambda index: m.player.setVisible(index != 6))
    m.stop.setText("Tạm dừng")


def scan(m):
    v = m.require()
    args = (
        m.workspace.home,
        v,
        m.importer.selected_roi(),
        m.ocr.engine.currentText(),
        frequency(m.ocr.fps.currentText()),
        m.ocr.conf.value(),
        m.ocr.read_span(),
        m.deep_model.currentText(),
    )
    names = m.editor.names
    steps = m.options.state()

    def done(result):
        m.deep_last = result
        work, rows, warn = result
        if warn:
            m.info("AI chưa hoàn tất. Giữ lời OCR và đánh dấu Needs Review. " + warn)
        if steps["send"]:
            m.workspace.send(rows)
        else:
            m.status.setText("Đã lưu kết quả. Nhấn Send to Editor khi sẵn sàng.")

    m.run(lambda j: deep.process(*args, j, names, steps), done,stage="deep")


def send(m):
    if not m.deep_last:
        raise ValueError("Hãy chạy quét chuyên sâu.")
    m.workspace.send(m.deep_last[1])


def open_files(m):
    path = m.workspace.home / "OCR"
    if not path.exists():
        raise ValueError("Chưa có bản quét.")
    folder(m.deep_last[0] if m.deep_last else path)


def process(m,prepared=None):
    from core import narration
    import time
    if m.options.state()["mix"] and m.options.state()["mp4"] and not m.check_mix():return
    info = m.report_settings("PROCESS TO MP4", time.monotonic())
    v = m.require()
    rows, cfg, tasks, q = m.quote(prepared=prepared)
    media21.audit(rows, v)
    if not m.options.allow(cfg):
        return
    if (
        cfg["backend"] in ("Google", "Azure")
        and q["chars"]
        and (
            not cfg["price"]
            or not m.ask(m.studio.cost.text() + " • Gửi đến dịch vụ trực tuyến có phí?")
        )
    ):
        raise ValueError("Kiểm tra đơn giá và xác nhận dịch vụ hoặc chọn Piper.")
    secret = m.studio.secret()
    opts = m.timing_options(cfg)
    opts.update(
        pause=m.pause.value(), loud=m.loud.isChecked()
    )
    c = m.encode.config()
    steps = m.options.state()
    if not steps["mix"]:
        opts["mode"] = 0
    dest = Path(m.output.path.text()) / (
        media21.check_name(m.output.name.text(), "mp4") + ".mp4"
    )

    def work(j):
        narration.setup(j,rows,cfg,dest.parent,dest.stem,info)
        report = j.report
        j.report(0.01, "Kiểm tra transcript")
        media21.audit(rows, v)
        j.report(0.03, "Tạo giọng AI")
        j.report = lambda f, msg: report(0.03 + 0.26 * f, "Tạo giọng • " + msg)
        paths = generate(tasks, secret, j, m.stats, q["chars"], m.retry_keys)
        j.report = lambda f, msg: report(0.30 + 0.70 * f, msg)
        if not steps["mp4"]:
            from core.auto_timing import align
            fitted,clips = align(rows,paths,v["duration"],opts,j)
            return None, 0, narration.save_track(j,v,fitted,clips,opts)
        p, peak = media21.render(v, rows, paths, opts, c, dest, j)
        return p, peak, j.track

    def done(result):
        p, peak, track = result
        m.output.refresh_tracks(track)
        m.status.setText("Đã lưu bản đọc • " + track.name)
        if p is None:
            m.tabs.setCurrentIndex(4)
            m.status.setText("Đã tạo giọng • " + track.name + " • Dừng trước khi trộn và xuất.")
            return
        m.output.last = p.parent
        m.peak.setFormat("MP4 nhanh • bỏ qua đo đỉnh" if peak is None else "Đỉnh bản trộn sau khi xử lý • %p%")
        m.peak.setValue(0 if peak is None else round(100 * peak))
        m.storage.complete(p)

    from . import resume13
    resume13.start(m,rows,cfg,tasks,"process")
    m.run(work, done)
