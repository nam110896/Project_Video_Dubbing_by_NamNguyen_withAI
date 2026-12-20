"""Property panel: read-only monitoring and explicit offline benchmark."""
import datetime
import json
import queue
import threading
import time
from .widgets import *
from core import performance18 as perf
from PySide6.QtWidgets import QSpinBox
from core import properties17 as diagnostics
from config.settings import DATA
from core.subtitle_manager import atomic


def gib(value):
    return "—" if value is None else f"{value/diagnostics.GB:.2f} GiB"


def percent(value):
    return "—" if value is None else f"{value:.1f}%"


class Properties(Page):
    def __init__(self, m):
        super().__init__(m)
        self.detail = None
        self.live = {}
        self.bench = None
        self.samples = 0
        self.peaks = {}
        self.monitor = diagnostics.Monitor()
        self.messages = queue.Queue()
        self.pending = set()
        self.last = None
        title(self.box, "Property • Cấu hình máy & AI Local")
        self.notice = label("Chọn làm mới để xem phần cứng, runtime AI và tài nguyên thực tế.")
        self.box.addWidget(self.notice)
        row(self.box, btn("Làm mới cấu hình", self.refresh, True),
            btn("Sao chép báo cáo", self.copy), btn("Xuất báo cáo TXT", self.save))
        title(self.box, "Hiệu suất trên máy này")
        mode,limit=perf.load()
        self.mode=combo(list(perf.MODES))
        self.mode.setCurrentText(mode)
        self.limit=QSpinBox()
        self.limit.setRange(1,10)
        self.limit.setValue(limit)
        self.limit.setPrefix("Tối đa ")
        self.limit.setVisible(mode=="Custom")
        self.mode.currentTextChanged.connect(lambda v:self.limit.setVisible(v=="Custom"))
        self.apply_btn=btn("Áp dụng",self.apply_mode,True)
        self.reset_btn=btn("Khôi phục Auto",self.reset_mode)
        self.release_btn=btn("Giải phóng RAM",self.release_ram)
        row(self.box,self.mode,self.limit,self.apply_btn)
        row(self.box,self.reset_btn,self.release_btn)
        self.policy_label=label("")
        self.box.addWidget(self.policy_label)
        title(self.box,"Xem trước • Số câu có thể xử lý cùng lúc")
        self.preview=QTableWidget(0,len(perf.MODES)+1)
        self.preview.setHorizontalHeaderLabels(["Thông số","Auto","Low Memory","Balanced","Maximum","Custom"])
        self.preview.verticalHeader().hide()
        self.preview.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.preview.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeToContents)
        self.preview.horizontalHeader().setMinimumSectionSize(100)
        self.preview.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.preview.setSelectionMode(QAbstractItemView.NoSelection)
        self.preview.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.box.addWidget(self.preview)
        self.box.addWidget(label("Mỗi bộ đọc dùng chung số worker cho các vai A/B/C. Local API, Edge, Azure và Google còn chịu giới hạn trong Cài đặt. Tải máy và dịch vụ có thể làm giảm số câu thực chạy."))
        self.preview_key=None
        self.comparison=perf.last_comparison()
        self.compare_title=label("So sánh cấu hình trước và sau")
        self.compare_title.setObjectName("head")
        self.box.addWidget(self.compare_title)
        self.compare_info=label("")
        self.box.addWidget(self.compare_info)
        self.compare_table=QTableWidget(8,3)
        self.compare_table.setHorizontalHeaderLabels(["Thông số","Trước","Sau"])
        self.compare_table.verticalHeader().hide()
        self.compare_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.compare_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.compare_table.setSelectionMode(QAbstractItemView.NoSelection)
        self.compare_table.setAlternatingRowColors(True)
        self.compare_table.setStyleSheet("QTableWidget { alternate-background-color: #172638; }")
        self.compare_table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.compare_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.box.addWidget(self.compare_table)
        self.compare_note=label("Hai cột dùng cùng một mẫu RAM/CPU. Số worker và luồng là dự kiến cho lượt mới, có thể giảm khi chạy. RAM dự phòng là mục tiêu, không phải RAM được đặt trước. Giữ nguyên giọng, số bước Nano, tốc độ đọc và project.")
        self.box.addWidget(self.compare_note)
        self.show_comparison()
        self.update_policy()
        self.mode.currentTextChanged.connect(self.update_policy)
        self.limit.valueChanged.connect(self.update_policy)
        self.all_results=[]
        self.previous_bench=perf.previous_bench()
        title(self.box, "Tài nguyên đang sử dụng")
        self.cpu_bar, self.ram_bar = QProgressBar(), QProgressBar()
        for bar in (self.cpu_bar, self.ram_bar):
            bar.setRange(0, 100)
            bar.setFormat("Chưa có dữ liệu")
        self.app_usage = label("CPU/RAM app • —")
        self.gpu_usage = label("GPU • —")
        self.form(("CPU toàn máy", self.cpu_bar), ("RAM toàn máy", self.ram_bar))
        self.box.addWidget(self.app_usage)
        self.box.addWidget(self.gpu_usage)
        title(self.box, "Thông tin hệ thống & khả năng AI")
        self.report_view = QPlainTextEdit()
        self.report_view.setReadOnly(True)
        self.report_view.setMinimumHeight(280)
        self.box.addWidget(self.report_view, 1)
        title(self.box, "Đo tốc độ giọng AI local")
        self.benchmark_button = btn("Benchmark giọng đang chọn (3 câu)", self.benchmark, True)
        self.all_btn=btn("Đo cả VieNeu và Piper",self.benchmark_all)
        row(self.box,self.benchmark_button,self.all_btn)
        self.bench_label = label("Chỉ VieNeu/Piper. Đo thời gian nạp mô hình, tạo âm thanh và độ dài audio; không dùng project hoặc Internet.")
        self.box.addWidget(self.bench_label)
        self.box.addWidget(label("Báo cáo chỉ chứa thông tin kỹ thuật, không chứa đường dẫn, lời thoại, API key, tên máy hay tài khoản. Không tự gửi dữ liệu."))
        self.timer = QTimer(self)
        self.timer.setInterval(800)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

    def show_comparison(self):
        d=self.comparison
        self.compare_table.setVisible(bool(d))
        self.compare_note.setVisible(bool(d))
        if not d:
            self.compare_info.setText("Bấm Áp dụng hoặc Khôi phục Auto để xem cấu hình trước và sau.")
            return
        count=sum(d["before"][k]!=d["after"][k] for k in d["before"])
        self.compare_info.setText(
            f"Lần áp dụng gần nhất: {d['captured_local'].replace('T',' ')} • "
            f"{count} thông số thay đổi\n"
            f"CPU {d['logical_cores'] or '—'} luồng • RAM trống {gib(d['ram_available_bytes'])} / {gib(d['ram_total_bytes'])}")
        fields=(("Chế độ đã lưu","selected"),("Chế độ thực thi","mode"),
                ("Trần worker local","worker_cap"),("Worker dự kiến","workers"),
                ("Luồng ONNX / worker VieNeu","threads"),("RAM dự phòng mục tiêu","reserve_gib"),
                ("Luồng OCR ONNX","ocr_threads"),("Tối đa câu / nhóm dịch NMT","nmt_max_batch"))
        for row_no,(caption,key) in enumerate(fields):
            old,new=d["before"][key],d["after"][key]
            def format_value(v):
                return f"{v} GiB" if key=="reserve_gib" else str(v)
            for column,value in enumerate((caption,format_value(old),format_value(new))):
                item=QTableWidgetItem(value)
                if column==2 and old!=new:
                    item.setForeground(QColor("#3ECFC1"))
                    font=item.font()
                    font.setBold(True)
                    item.setFont(font)
                self.compare_table.setItem(row_no,column,item)
        self.compare_table.resizeRowsToContents()
        height=self.compare_table.horizontalHeader().height()+sum(self.compare_table.rowHeight(i) for i in range(len(fields)))+4
        self.compare_table.setFixedHeight(height)

    def update_preview(self,plans,selected):
        key=(selected,plans)
        if key==self.preview_key:
            return
        self.preview_key=key
        self.preview.horizontalHeaderItem(1).setToolTip("Auto → "+plans["Auto Optimize"]["mode"])
        rows=[(name,[p["by_engine"][name] for p in plans.values()]) for name in perf.ENGINES]
        for caption,k in (("Trần worker","worker_cap"),("Luồng / worker VieNeu","threads"),("RAM dự phòng (GiB)","reserve_gib"),("Luồng OCR ONNX","ocr_threads"),("Câu / nhóm dịch NMT","nmt_max_batch")):
            rows.append((caption,[p[k] for p in plans.values()]))
        self.preview.setRowCount(len(rows))
        for i,(caption,values) in enumerate(rows):
            for j,value in enumerate([caption]+values):
                item=QTableWidgetItem(str(value))
                if j:
                    item.setTextAlignment(Qt.AlignCenter)
                    if perf.MODES[j-1]==selected:
                        item.setBackground(QColor("#104640"))
                        item.setForeground(QColor("#a1fff0"))
                self.preview.setItem(i,j,item)
        self.preview.resizeRowsToContents()
        self.preview.setFixedHeight(self.preview.horizontalHeader().sizeHint().height()+sum(self.preview.rowHeight(i) for i in range(len(rows)))+22)

    def update_policy(self,*args):
        plans=perf.preview_modes(self.limit.value(),self.m.studio.worker_counts)
        selected=self.mode.currentText()
        self.update_preview(plans,selected)
        policy=perf.current()
        saved,cap=perf.load()
        pending=(saved!=self.mode.currentText() or (saved=="Custom" and cap!=self.limit.value()))
        text=(f"Đã lưu: {saved} → {policy['mode']} • Dự kiến cho lượt mới: "
              f"{policy['workers']} worker • {policy['threads']} luồng ONNX/worker VieNeu "
              f"• RAM dự phòng {policy['reserve_gib']} GiB")
        if pending:
            draft=plans[selected]
            text+=f"\nXem trước {selected} ({draft['mode']}) • {draft['workers']} worker local • {draft['threads']} luồng ONNX/worker VieNeu • RAM dự phòng {draft['reserve_gib']} GiB. Lựa chọn mới chưa được áp dụng."
        if self.m.worker:
            job=self.m.worker.job
            active=getattr(job,"perf18",None)
            state=getattr(job,"perf18_state",None)
            if state=="waiting_ram":
                text+="\nTTS local: đang chờ RAM phục hồi."
            elif active and state=="running":
                text+=f"\nTTS local đang chạy: pool {active['workers']} worker"
                if active.get("backend")=="VieNeu-TTS":
                    text+=f" • {active['threads']} luồng ONNX/worker"
            else:
                text+="\nĐang xử lý tác vụ; chưa có pool TTS local hoạt động."
        self.policy_label.setText(text)

    def apply_mode(self):
        if self.m.worker:
            return
        try:
            self.comparison=perf.apply_comparison(self.mode.currentText(),self.limit.value())
        except (OSError,ValueError):
            self.notice.setText("Không lưu được cấu hình hiệu suất. Cấu hình trước được giữ nguyên.")
            return
        self.show_comparison()
        self.update_policy()
        self.m.studio.refresh_workers()
        self.notice.setText("Đã áp dụng trên máy này. Xem bảng so sánh bên dưới.")

    def reset_mode(self):
        if self.m.worker:
            return
        self.mode.setCurrentIndex(0)
        self.limit.setValue(2)
        self.apply_mode()

    def release_ram(self):
        if self.m.worker:
            return
        def run(job):
            perf.release()
            return True
        def done(_):
            self.sample()
            self.notice.setText("Đã dọn bộ nhớ đệm dịch và đóng máy chủ AI do app quản lý.")
        self.m.run(run,done,no_retry=True)

    def benchmark_all(self):
        if self.m.worker:
            return
        from tts.multi import voices
        from core.video_reader import Cancelled
        base=self.settings()
        self.all_results=[]
        def run(job):
            for kind in perf.LOCAL:
                job.check()
                perf.release()
                perf.guard(job,0)
                try:
                    names=voices(kind)
                    cfg=dict(base,backend=kind,voice=names[0] if names else "",rate=1.0)
                    result=diagnostics.benchmark(cfg,job)
                except Cancelled:
                    raise
                except Exception as e:
                    result=dict(backend=kind,error=type(e).__name__)
                self.all_results.append(result)
            return self.all_results
        def done(results):
            perf.record_bench(results)
            self.bench_label.setText(" • ".join(d["backend"]+" "+(str(d["audio_seconds_per_second"])+"×" if "audio_seconds_per_second" in d else "lỗi "+d["error"]) for d in results))
        self.m.run(run,done,no_retry=True)

    def start_task(self, kind, func):
        if kind in self.pending:
            return
        self.pending.add(kind)
        inbox = self.messages
        def run():
            try:
                inbox.put((kind, func(), None))
            except Exception as e:
                inbox.put((kind, None, type(e).__name__))
        threading.Thread(target=run, daemon=True, name="Property-"+kind).start()

    def refresh(self):
        self.notice.setText("Đang kiểm tra phần cứng và runtime…")
        self.start_task("inventory", diagnostics.inventory)
        self.sample()

    def sample(self):
        disks = {"App data": DATA}
        ws = getattr(self.m, "workspace", None)
        if ws and ws.portable:
            disks["Project"] = ws.portable
        # If a user-selected output directory does not exist, inspect its existing ancestor.
        try:
            p = Path(self.m.output.path.text())
            if p.is_absolute():
                while not p.exists() and p != p.parent:
                    p = p.parent
                if p.exists():
                    disks["Output"] = p
        except (OSError, ValueError):
            pass
        self.start_task("sample", lambda: self.monitor.sample(disks))

    def settings(self):
        studio = self.m.studio
        return dict(backend=studio.backend.currentText(), workers=studio.workers.value(),
                    nano_steps=8 if studio.nano_mode.currentIndex()==1 else 16,
                    speech_rate=studio.rate.value(), max_speech_rate=studio.high.value(),
                    ocr_engine=self.m.ocr.engine.currentText(), ocr_frequency=self.m.ocr.fps.currentText())

    def job(self):
        worker = self.m.worker
        if not worker:
            return {"running": False}
        # No free-form log/step strings: they may carry private paths or dialogue.
        record = getattr(worker, "record", None)
        return dict(running=True, progress_pct=worker.fraction, tts_active_slots=getattr(worker.job,"tts_slots",None),
                    elapsed_seconds=round(max(0, time.monotonic()-self.m.begin)),
                    resumable_record=bool(record))

    def data(self):
        return dict(estimated_workers_by_engine=perf.preview_modes(perf.load()[1],self.m.studio.worker_counts)[perf.load()[0]]["by_engine"],schema=1, app_version=diagnostics.VERSION, captured_local=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                    previous_benchmark=self.previous_bench,device_policy=perf.current(), last_performance_comparison=self.comparison, benchmark_all=list(self.all_results),
                    active_policy=getattr(self.m.worker.job,"perf18",None) if self.m.worker and getattr(self.m.worker.job,"perf18_state",None)=="running" else None,
                    local_tts_state=getattr(self.m.worker.job,"perf18_state",None) if self.m.worker else None,
                    machine=self.detail, live=self.live, property_samples=self.samples, observed_peaks=self.peaks,
                    selected_settings=self.settings(), job=self.job(), benchmark=self.bench,
                    session_tts_counts={k:self.m.stats.get(k,0) for k in ("generated","cached","failed","retried")},
                    recommendations=diagnostics.recommendation(self.detail,self.live,self.settings()))

    def report(self):
        return json.dumps(self.data(), ensure_ascii=False, indent=2)

    def copy(self):
        QApplication.clipboard().setText(self.report())
        self.notice.setText("Đã sao chép báo cáo kỹ thuật.")

    def save(self):
        p = QFileDialog.getSaveFileName(self, "Xuất báo cáo Property", "VideoDubber_Property.txt", "Text (*.txt)")[0]
        if p:
            try:
                atomic(Path(p), self.report()+"\n")
                self.notice.setText("Đã xuất báo cáo. Bạn có thể gửi file này để phân tích.")
            except OSError:
                self.notice.setText("Không ghi được báo cáo. Chọn thư mục khác.")

    def benchmark(self):
        if self.m.worker:
            return
        cfg = self.settings()
        if cfg["backend"] not in ("VieNeu-TTS", "Piper"):
            self.notice.setText("Chọn VieNeu hoặc Piper trong Giọng AI rồi thử lại.")
            return
        cfg.update(voice=self.m.studio.voices["A"].currentText(), rate=cfg["speech_rate"])
        self.bench = None
        def finished(result):
            self.bench = result
            perf.record_bench([result])
            self.bench_label.setText(f"Nạp: {result['model_load_seconds']} s • Tạo: {result['synthesis_seconds']} s • Audio: {result['audio_seconds']} s • {result['audio_seconds_per_second']}× realtime (1 luồng)")
            self.render()
        def run(job):
            perf.boundary()
            perf.guard(job,0)
            return diagnostics.benchmark(cfg,job)
        self.m.run(run, finished, no_retry=True)

    def tick(self):
        while True:
            try:
                kind, result, error = self.messages.get_nowait()
            except queue.Empty:
                break
            self.pending.discard(kind)
            if error:
                self.notice.setText("Không đọc được một phần dữ liệu ("+error+"). Có thể làm mới.")
            elif kind == "inventory":
                self.detail = result
                self.notice.setText("Đã kiểm tra cấu hình • dữ liệu không xác định được để trống.")
            else:
                self.live = result
                self.samples += 1
                for key in ("system_cpu_pct","app_cpu_pct","app_ram_bytes"):
                    value = result.get(key)
                    if value is not None:
                        self.peaks[key] = max(value, self.peaks.get(key, 0))
        if not self.isVisible():
            if not self.m.worker and (self.m.studio.isVisible() or self.m.options.isVisible()):
                self.m.studio.refresh_workers()
            return
        if self.last is None:
            self.refresh()
            self.last = time.monotonic()
        elif time.monotonic()-self.last >= 3:
            self.sample()
            self.last = time.monotonic()
        self.m.studio.refresh_workers()
        self.update_policy()
        for b in (self.apply_btn,self.reset_btn,self.release_btn,self.all_btn,self.mode):
            b.setEnabled(not self.m.worker)
        self.limit.setEnabled(not self.m.worker)
        self.benchmark_button.setEnabled(not self.m.worker and self.settings()["backend"] in ("VieNeu-TTS","Piper"))
        self.render()

    def render(self):
        d = self.live
        cpu = d.get("system_cpu_pct")
        total, available = d.get("ram_total_bytes"), d.get("ram_available_bytes")
        ram = 100*(total-available)/total if total and available is not None else None
        for bar, val in ((self.cpu_bar,cpu),(self.ram_bar,ram)):
            bar.setValue(round(val) if val is not None else 0)
            bar.setFormat(percent(val) if val is not None else "Chưa có dữ liệu")
        self.app_usage.setText(f"RAM {gib(total)} • còn {gib(available)} | App: CPU {percent(d.get('app_cpu_pct'))} • RAM {gib(d.get('app_ram_bytes'))} (tiến trình chính)")
        gpus = d.get("nvidia") or []
        self.gpu_usage.setText("\n".join(f"{g['name']} • GPU {percent(g['utilization_pct'])} • VRAM {g['vram_used_mib'] if g['vram_used_mib'] is not None else '—'}/{g['vram_total_mib'] if g['vram_total_mib'] is not None else '—'} MiB" for g in gpus)
                               or "GPU: chưa đọc được tải/VRAM NVIDIA; xem danh sách GPU bên dưới.")
        detail = self.detail or {}
        lines = [f"App {diagnostics.VERSION} | {detail.get('os','—')} {detail.get('os_version','')} {detail.get('architecture','')}",
                 "CPU: " + "; ".join(f"{c['name']} • {c.get('physical_cores','—')} core / {c.get('logical_cores','—')} thread" for c in detail.get("cpu",[])),
                 "GPU: " + ("; ".join(f"{g['name']} (driver {g.get('driver','—')})" for g in detail.get("gpu",[]) or gpus) or "Chưa xác định"),
                 "ONNX providers: " + (", ".join(detail.get("onnx_providers") or []) or "Chưa xác định"),
                 "Runtime: " + " | ".join(f"{k} {v or 'chưa xác minh'}" for k,v in detail.get("runtime_versions",{}).items()),
                 "FFmpeg: " + str(detail.get("ffmpeg_version") or "—") + " | Encoder liệt kê: " + ", ".join(detail.get("ffmpeg_listed_encoders",[])),
                 "Mô hình local: " + " | ".join(f"{k}: {'có file' if v else 'thiếu file'}" for k,v in detail.get("local_models",{}).items())]
        for name, disk in d.get("disks",{}).items():
            lines.append(f"Ổ {name}: " + (f"còn {gib(disk['free_bytes'])} / {gib(disk['total_bytes'])}" if disk else "—"))
        s = self.settings()
        lines.extend(["", f"Đang chọn: {s['backend']} • {s['workers']} luồng • {s['nano_steps']} bước Nano • tốc độ đọc {s['speech_rate']}×",
                      f"OCR: {s['ocr_engine']} • {s['ocr_frequency']}",
                      "Tác vụ: " + (str(self.job().get("progress_pct"))+"% • đang xử lý" if self.m.worker else "Rảnh"),
                      "", "Đề xuất:"] + diagnostics.recommendation(detail,d,s))
        report = "\n".join(lines)
        if self.report_view.toPlainText()!=report:
            scroll = self.report_view.verticalScrollBar()
            pos = scroll.value()
            self.report_view.setPlainText(report)
            scroll.setValue(pos)


def install(m):
    m.properties = Properties(m)
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setWidget(m.properties)
    m.property_index = m.tabs.addTab(area, "Property")
    m.tabs.currentChanged.connect(lambda index: m.player.setVisible(index not in (6,m.property_index)))


def lock_tabs(m, busy):
    """Keep current page read-only and Property accessible during a task."""
    if busy:
        m._enabled_tabs = [m.tabs.isTabEnabled(i) for i in range(m.tabs.count())]
        current = m.tabs.currentIndex()
        m._disabled_page = m.tabs.widget(current) if current != m.property_index else None
        if m._disabled_page:
            m._disabled_page.setEnabled(False)
        for i in range(m.tabs.count()):
            if i not in (current, m.property_index):
                m.tabs.setTabEnabled(i, False)
    else:
        for i, enabled in enumerate(getattr(m,"_enabled_tabs",[])):
            m.tabs.setTabEnabled(i, enabled)
        page = getattr(m,"_disabled_page",None)
        if page:
            page.setEnabled(True)
        m._disabled_page = None
