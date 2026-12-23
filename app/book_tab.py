"""Đọc sách: independent transcript, voice selection and durable audiobook runs."""
from .widgets import *
from PySide6.QtWidgets import QDialog
import json
from PySide6.QtCore import QLockFile, QSettings
from PySide6.QtGui import QBrush
from core import book27 as book, reader28 as reader
from config.settings import DATA
from tts.multi import voices
from tts import pronunciation as pron
from core.subtitle_manager import atomic
from tts.azure_tts import AZURE


class Book(Page):
    def __init__(self, m):
        super().__init__(m)
        self.root = DATA / "Studio21" / "Projects"
        self.home = self.lock = None
        self.prefs = QSettings("VietDubPro", "Books27")
        self.loading = True
        self.dirty = False
        self.split_key = ""
        self.extra = {}
        self.last_output = None
        title(self.box, "Đọc sách • Tạo sách nói tiếng Việt")
        self.known = combo([])
        row(self.box, self.known, btn("Mở sách", self.open_selected),
            btn("Mở thư mục dự án", self.choose), btn("Sách mới", self.new))
        self.name = QLineEdit("user")
        self.form(("Tên dự án", self.name))
        self.location = label("Chưa tạo dự án • Tự lưu khi xử lý")
        self.box.addWidget(self.location)
        self.source = QPlainTextEdit()
        self.source.setPlaceholderText("Dán văn bản Việt – Anh hoặc nhập tệp TXT (UTF-8 / UTF-16 có BOM).")
        self.source.setMinimumHeight(120)
        self.source.setMaximumHeight(210)
        self.box.addWidget(self.source)
        row(self.box, btn("Nhập TXT", self.import_txt),
            btn("Lọc văn bản", self.filter_text), btn("Process Transcript", self.segment, True),
            btn("Lưu dự án", self.save_clicked))
        self.audit=QPlainTextEdit()
        self.audit.setReadOnly(True)
        self.audit.setMaximumHeight(95)
        self.audit.hide()
        self.undo_filter=btn("Hoàn tác lọc", self.undo_clean)
        self.undo_filter.setEnabled(False)
        row(self.box,self.undo_filter,btn("Xem phần đã lọc",lambda:self.audit.setVisible(self.audit.isHidden())),btn("Lấy văn bản từ Biên tập",self.from_editor))
        self.box.addWidget(self.audit)
        self.count = label("Chưa có đoạn văn")
        self.box.addWidget(self.count)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["STT", "Đoạn đọc", "Số chữ", "Ngắt", "VI / EN"])
        self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1,QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2,QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3,QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setMinimumHeight(200)
        self.vertical = self.table.verticalHeader()
        self.vertical.setVisible(False)
        self.box.addWidget(self.table)
        self.undo_rows=btn("Hoàn tác bảng",self.undo_table)
        self.undo_rows.setEnabled(False)
        row(self.box,btn("Chọn hết",self.table.selectAll),btn("Bỏ chọn",self.table.clearSelection),
            btn("Gộp ≤ 15 chữ",lambda:self.modify(True)),btn("Xóa đã chọn",lambda:self.modify(False)),self.undo_rows)
        row(self.box,btn("Xuất bảng TXT",self.export_txt),btn("Nghe thử đoạn chọn", self.preview),
            btn("Cập nhật ký tự đọc tiếng",lambda:self.dictionary_dialog(True)))
        self.summary=label("")
        self.shared=QCheckBox("Dùng chung giọng Việt với video • Vai A")
        self.shared.setChecked(True)
        self.read_mode=combo(["Auto • VI + EN","Vietnamese only","English only"])
        self.read_mode.currentIndexChanged.connect(self.changed)
        row(self.box,label("Language"),self.read_mode)
        self.english=combo(reader.ENGLISH)
        self.shared.hide()
        row(self.box,self.summary,btn("Mở Giọng AI",lambda:m.tabs.setCurrentIndex(3)))
        m.audition.box.insertLayout(1, enrow:=QHBoxLayout())
        for control in (label("Giọng Anh • Đọc sách"),self.english,btn("Tải và cài giọng Anh",self.install_en,True)):enrow.addWidget(control)
        self.native=QCheckBox("Ưu tiên giọng Anh cho đoạn EN trong sách")
        self.native.toggled.connect(self.changed)
        m.audition.box.insertWidget(2,self.native)
        self.independent=Page(m)
        self.box.addWidget(self.independent)
        self.backend = combo(list(book.BACKENDS))
        self.voice = combo([])
        self.rate = number(.5,1.35,1,.05)
        self.pitch = number(-10,10,0,1,0)
        self.nano = combo(["Chuẩn • 16 bước","Nhanh • 8 bước"])
        self.local_model = QLineEdit()
        self.price = number(0,100000,0,.5,4)
        self.independent.form(("Bộ đọc AI",self.backend),("Giọng",self.voice),
                  ("Tốc độ (×)",self.rate),("Cao độ",self.pitch),("VieNeu",self.nano),
                  ("Local API • model",self.local_model),("USD / triệu ký tự",self.price))
        self.provider_note = label("")
        self.independent.box.addWidget(self.provider_note)
        self.dictionary = QPlainTextEdit()
        self.independent.box.addWidget(btn("Lấy thông số từ Giọng AI", self.copy_settings))
        title(self.box, "Ghép và xuất âm thanh")
        self.sentence_pause = number(0,3,.18,.05)
        self.paragraph_pause = number(0,3,.45,.05)
        self.format = combo(["MP3","WAV"])
        self.form(("Nghỉ cuối câu (giây)",self.sentence_pause),
                  ("Nghỉ cuối đoạn văn (giây)",self.paragraph_pause),("File âm thanh",self.format))
        self.start_button = btn("Tạo giọng AI và xuất", lambda:self.start(resuming=False), True)
        self.resume_button = btn("Tiếp tục", lambda:self.start(resuming=True), True)
        self.export_button = btn("Chỉ ghép / xuất lại",lambda:self.start(True))
        self.cancel_button = btn("Hủy lượt", self.discard)
        row(self.box,self.start_button,self.resume_button,self.export_button,self.cancel_button)
        self.result_note = label("")
        self.box.addWidget(self.result_note)
        row(self.box,btn("Nghe sách đã xuất", self.play_output),
            btn("Mở nơi lưu sách", self.open_output))
        self.auto_clean=QCheckBox("Dọn đệm giọng sau khi xuất thành công • Ghép lại cần tạo lại giọng")
        self.auto_clean.setChecked(self.prefs.value("clean31",False,type=bool))
        self.auto_clean.toggled.connect(lambda v:self.prefs.setValue("clean31",v))
        row(self.box,self.auto_clean,btn("Dọn dẹp dự án sách",self.cleanup))
        self.box.addStretch()
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.autosave)
        self.shared.toggled.connect(self.sync_shared)
        self.english.currentIndexChanged.connect(self.changed)
        m.tabs.currentChanged.connect(lambda i:self.sync_shared() if i==getattr(m,"book_index",-2) else None)
        self.source.textChanged.connect(self.changed)
        self.restore_draft=btn("Khôi phục bản trước",self.restore_source)
        self.box.insertWidget(5,self.restore_draft)
        self.restore_draft.hide()
        self.name.textChanged.connect(self.changed)
        self.table.itemChanged.connect(self.edited)
        self.backend.currentTextChanged.connect(self.backend_changed)
        for w, signal in [(self.voice,"currentTextChanged"),(self.rate,"valueChanged"),
                          (self.pitch,"valueChanged"),(self.nano,"currentIndexChanged"),
                          (self.local_model,"textChanged"),(self.price,"valueChanged"),
                          (self.dictionary,"textChanged"),(self.sentence_pause,"valueChanged"),
                          (self.paragraph_pause,"valueChanged"),(self.format,"currentIndexChanged")]:
            getattr(w,signal).connect(self.changed)
        self.loading = False
        self.backend_changed()
        self.dirty = False
        self.backend_changed_controls()
        for control, signal in [(m.studio.backend,"currentTextChanged"),(m.studio.rate,"valueChanged"),(m.studio.voices["A"],"currentTextChanged")]:
            getattr(control,signal).connect(lambda *_: self.sync_shared() if self.shared.isChecked() and not self.loading else None)

    def cleanup(self,automatic=False):
        if self.m.worker or not self.home:return
        files=book.cleanable(self.home)
        if not files:
            self.m.status.setText("Không có đệm cần dọn hoặc còn lượt sách đang dở.")
            return
        size=sum(p.stat().st_size for p in files)
        if not automatic and not self.m.ask(f"Dọn {len(files)} đoạn • {size/2**20:.1f} MB? Giữ văn bản và bản xuất. Đọc lại có thể phát sinh phí."):return
        from core import local229
        items={p:(local229.identity(p),"Đệm") for p in files}
        deleted,failed=local229.remove(items)
        self.m.status.setText(f"Đã dọn {len(deleted)} đoạn • Lỗi {len(failed)} • Giữ bản xuất và transcript")

    def modify(self,merge):
        if self.m.worker:return
        ids=[i.row() for i in self.table.selectionModel().selectedRows()]
        rows=self.rows()
        after=book.edit_rows(rows,ids,merge)
        if not merge and not self.m.ask(f"Xóa {len(ids)} dòng khỏi bảng đọc?"):return
        history=book.safe_dir(self.ensure_home(),"History")
        atomic(history/"before-edit.json",json.dumps(rows,ensure_ascii=False))
        self.fill(after)
        self.undo_rows.setEnabled(True)
        self.save_clicked()

    def undo_table(self):
        if not self.home or self.m.worker:return
        p=book.safe_dir(self.home,"History")/"before-edit.json"
        if p.is_file() and not book.linked(p):
            self.fill(json.loads(p.read_text("utf8")))
            self.save_clicked()
            p.unlink()
            self.undo_rows.setEnabled(False)

    def install_en(self, select=True):
        if getattr(self.m,"background30",False):
            raise ValueError("Piper English • Thử giọng → Tải và cài giọng Anh • Retry")
        from .english312 import EnglishVoice
        if not EnglishVoice(self).exec():
            return False
        if select:
            self.english.setCurrentIndex(0)
        studio = self.m.studio
        if studio.language.currentIndex() and studio.backend.currentText()=="Piper":
            studio.lang_status.setText("Offline")
            studio.cost.setText("Piper • English • Offline")
        self.result_note.setText("Đã cài Piper English")
        self.m.info("Piper English • Offline • OK")
        return True

    def from_editor(self):
        text="\n\n".join(r["text"] for r in self.m.editor.rows())
        if text and self.new():
            self.source.setPlainText(text)
            self.segment()

    def sync_shared(self,*_):
        if self.loading or self.m.worker:return
        if self.shared.isChecked():
            keep=False
            if self.home and self.table.rowCount():
                try:keep=book.read_run(self.home,self.checked_rows(),self.book_settings()).get("status") in ("generating","merging","stopped","error")
                except (OSError,ValueError,TypeError):pass
            if not keep:self.copy_settings()
        self.backend_changed_controls()
        self.changed()

    def backend_changed_controls(self):
        enabled=not self.shared.isChecked()
        self.independent.hide()
        self.summary.setText(("Giọng dự án • " if enabled else "Vai A • ")+self.backend.currentText()+" • "+self.voice.currentText()+f" • {self.rate.value():.2f}×")
        for w in (self.backend,self.voice,self.rate,self.dictionary):w.setEnabled(enabled)
        kind=self.backend.currentText()
        self.nano.setEnabled(enabled and kind=="VieNeu-TTS")
        self.local_model.setEnabled(enabled and kind=="Local API")
        for w in (self.price,self.pitch):w.setEnabled(enabled and kind in ("Azure","Google"))

    def initialize(self):
        self.loading = True
        try:
            self.copy_settings()
            self.load_list()
            old = self.prefs.value("last", "")
            if not getattr(self.m,"queue_managed",False) and old and (Path(old)/book.PROJECT).is_file():
                self.open_project(Path(old))
        except (OSError,ValueError,KeyError,TypeError) as e:
            self.result_note.setText("Chưa mở sách gần nhất • " + str(e))
        finally:
            self.loading = False
            self.dirty = False
            self.timer.stop()
            self.update_status()

    def book_settings(self):
        return book.clean_options(dict(
            read_mode=self.read_mode.currentIndex(),native_en=self.native.isChecked(),shared=self.shared.isChecked(),smart=False,english=self.english.currentText(),backend=self.backend.currentText(), voice=self.voice.currentText(),
            rate=self.rate.value(), pitch=self.pitch.value(), price=self.price.value(),
            nano_steps=8 if self.nano.currentIndex()==1 else 16,
            dict=self.dictionary.toPlainText(),local_model=self.local_model.text(),
            worker_counts=self.extra.get("worker_counts",{}),
            sentence_pause=self.sentence_pause.value(), paragraph_pause=self.paragraph_pause.value(),
            format=self.format.currentText().lower()))

    def copy_settings(self):
        c = self.m.studio.cfg()
        options = self.book_settings()
        options.update(backend=c["backend"],voice=c["voices"]["A"],rate=c["rate"],
                       pitch=c["pitch"],price=c["price"],dict=c["dict"],local_model=c["local_model"],
                       nano_steps=c.get("nano_steps",16),worker_counts=c.get("worker_counts",{}))
        if not c.get("native_en") and self.voice.currentText().startswith(("en-","Piper • en_")):
            options["read_mode"]=0
        if c.get("native_en"):
            options.update(read_mode=2,native_en=True,dict="")
            if c["voices"]["A"] in reader.ENGLISH:options["english"]=c["voices"]["A"]
        self.restore_options(options)
        self.changed()

    def restore_options(self, cfg):
        old = self.loading
        self.loading = True
        try:
            cfg = book.clean_options(cfg)
            self.extra = cfg
            self.shared.setChecked(True)
            self.read_mode.setCurrentIndex(cfg["read_mode"])
            self.native.setChecked(cfg["native_en"])
            self.english.setCurrentText(cfg["english"])
            self.backend.setCurrentText(cfg["backend"])
            self.backend_changed()
            if cfg["voice"] and self.voice.findText(cfg["voice"]) < 0:
                self.voice.addItem(cfg["voice"])
            self.voice.setCurrentText(cfg["voice"])
            for name in ("rate","pitch","price","sentence_pause","paragraph_pause"):
                getattr(self,name).setValue(float(cfg[name]))
            self.nano.setCurrentIndex(int(cfg["nano_steps"]==8))
            self.local_model.setText(cfg["local_model"])
            self.dictionary.setPlainText(cfg["dict"])
            self.format.setCurrentText(cfg["format"].upper())
            self.backend_changed_controls()
        finally:
            self.loading = old

    def backend_changed(self,*_):
        kind = self.backend.currentText()
        before = self.voice.currentText()
        names = list(AZURE if kind=="Azure" else voices(kind))
        if kind=="Google":
            names = sorted(getattr(self.m.studio,"genders",{}))
            if self.m.studio.backend.currentText()=="Google":
                names += [self.m.studio.voices["A"].currentText()]
        self.voice.blockSignals(True)
        self.voice.clear()
        self.voice.setEditable(kind in ("Google","Local API"))
        self.voice.addItems(list(dict.fromkeys(x for x in names if x)))
        if before in names:
            self.voice.setCurrentText(before)
        self.voice.blockSignals(False)
        self.nano.setEnabled(kind=="VieNeu-TTS")
        self.pitch.setEnabled(kind in ("Azure","Google"))
        self.price.setEnabled(kind in ("Azure","Google"))
        self.local_model.setEnabled(kind=="Local API")
        text = ("Offline • số luồng tự điều chỉnh theo Property" if kind in ("VieNeu-TTS","Piper")
                else "Local API trên máy • nhập model và giọng"
                if kind=="Local API" else "Online • cần mạng; Azure/Google dùng đăng nhập ở tab Giọng AI")
        self.provider_note.setText(text)
        self.changed()

    def rows(self):
        result=[]
        for i in range(self.table.rowCount()):
            item=self.table.item(i,1)
            r=dict(text=item.text(),pause=self.table.item(i,3).data(Qt.UserRole))
            lang=self.table.item(i,4)
            if lang.text().upper()!="VI" or lang.data(Qt.UserRole):r["lang"]=lang.text().lower().replace("vi + en","auto")
            result.append(r)
        return result

    def fill(self, rows):
        self.undo_rows.setEnabled(False)
        old=self.loading
        self.loading=True
        self.table.blockSignals(True)
        self.table.setUpdatesEnabled(False)
        try:
            self.table.setRowCount(len(rows))
            for i,r in enumerate(rows):
                for col, text in ((0,str(i+1)),(1,r["text"]),(2,str(len(book.words(r["text"])))),(3,self.pause_name(r["pause"]))):
                    item=QTableWidgetItem(text)
                    if col!=1:
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    if col==3:
                        item.setData(Qt.UserRole,r["pause"])
                    self.table.setItem(i,col,item)
                tag=QTableWidgetItem("VI + EN" if r.get("lang")=="auto" else r.get("lang","vi").upper())
                tag.setData(Qt.UserRole,"lang" in r)
                self.table.setItem(i,4,tag)
                self.color_count(i)
        finally:
            self.table.setUpdatesEnabled(True)
            self.table.blockSignals(False)
            self.loading=old

    @staticmethod
    def pause_name(kind):
        return {"chunk":"Liền","phrase":"Cụm","sentence":"Câu","paragraph":"Đoạn"}[kind]

    def color_count(self,i):
        cell=self.table.item(i,2)
        n=int(cell.text())
        cell.setForeground(QBrush(QColor("#ffad7a" if n<1 or n>15 else "#a7d8d2")))

    def edited(self,item):
        if item.column()==4 and not self.loading:
            self.changed()
            return
        if self.loading or item.column()!=1:
            return
        self.table.blockSignals(True)
        try:
            row=item.row()
            tokens=book.words(item.text())
            self.table.item(row,2).setText(str(len(tokens)))
            self.color_count(row)
            p=self.table.item(row,3)
            if p.data(Qt.UserRole)!="paragraph":
                kind=book.boundary(tokens[-1]) if tokens else "chunk"
                p.setData(Qt.UserRole,kind)
                p.setText(self.pause_name(kind))
        finally:
            self.table.blockSignals(False)
        self.changed()

    def changed(self,*_):
        if self.loading:
            return
        self.dirty=True
        self.timer.start(650)
        self.count.setText(f"{self.table.rowCount()} đoạn • " + (
            "Văn bản đã đổi; cần Process Transcript" if self.table.rowCount() and
            self.split_key!=book.source_key(self.source.toPlainText()) else "Tối đa 15 chữ/đoạn"))

    def route310(self,rows):
        mode=self.read_mode.currentIndex()
        if mode==1:return [dict(r,lang="vi") for r in rows]
        if mode==2:
            # Shared English role A uses the main engine (including authenticated providers).
            shared=self.voice.currentText().startswith(("en-","Piper • en_"))
            return [dict(r,lang="vi" if shared else "en") for r in rows]
        return book.expand(rows)

    def checked_rows(self):
        if self.split_key!=book.source_key(self.source.toPlainText()):
            raise ValueError("Văn bản đã đổi. Bấm Process Transcript rồi kiểm tra các đoạn.")
        rows=self.rows()
        book.validate_segments(rows)
        rows=self.route310(rows)
        if any(r.get("lang","vi") not in ("vi","en") for r in rows):raise ValueError("Ngôn ngữ cần là VI hoặc EN.")
        return pron.spoken_rows(rows,self.book_settings())

    def lock_project(self,p):
        lock=QLockFile(str(p/".book.lock"))
        if not lock.tryLock(0):
            raise ValueError("Dự án sách đang mở trong một cửa sổ khác. Đóng cửa sổ đó trước.")
        return lock

    def ensure_home(self):
        if self.home is None:
            p=book.create(self.root,self.name.text())
            self.lock=self.lock_project(p)
            self.home=p
            if not getattr(self.m,"background30",False):self.prefs.setValue("last",str(p))
            self.location.setText(str(p))
            self.load_list()
        return self.home

    def flush(self,force=False):
        self.timer.stop()
        if self.loading or (not force and not self.dirty):
            return True
        if self.home is None and not self.source.toPlainText().strip() and not self.table.rowCount():
            return True
        try:
            p=self.ensure_home()
            if self.split_key and self.split_key!=book.source_key(self.source.toPlainText()) and (p/book.PROJECT).exists():
                old=book.load(p)
                if old.get("split_key")==book.source_key(old["source"]):
                    atomic(book.safe_dir(p,"History")/"before-source-change.json",json.dumps(old,ensure_ascii=False))
            book.save(p,self.name.text().strip() or "user",self.source.toPlainText(),self.rows(),self.split_key,self.book_settings())
            self.dirty=False
            self.load_list()
            return True
        except (OSError,ValueError,TypeError) as e:
            self.result_note.setText("Chưa lưu sách • "+str(e))
            return False

    def autosave(self):
        if self.m.worker:
            return
        if self.home is not None or self.source.toPlainText().strip():
            self.flush()
        self.update_status()

    def save_clicked(self):
        if not self.flush(True):
            raise ValueError(self.result_note.text())
        self.update_status()
        self.m.status.setText("Đã lưu dự án sách")

    def load_list(self):
        base=book.safe_dir(self.root)
        self.known.blockSignals(True)
        self.known.clear()
        for p in sorted([*base.glob("*_read_project*"),*(base.parent/"Books").glob("project-*")]):
            if (p/book.PROJECT).is_file():
                self.known.addItem(p.name,str(p))
        if self.home:
            if self.known.findData(str(self.home))<0:
                self.known.addItem(self.home.name,str(self.home))
            self.known.setCurrentIndex(self.known.findData(str(self.home)))
        self.known.blockSignals(False)

    def open_selected(self):
        if self.known.currentData():
            self.open_project(Path(self.known.currentData()))

    def choose(self):
        p=QFileDialog.getExistingDirectory(self,"Chọn thư mục dự án sách",str(self.root))
        if p:
            self.open_project(Path(p))

    def open_project(self,p):
        if self.m.worker:
            return
        p=p.resolve()
        if self.home==p:
            return
        if not self.flush():
            raise ValueError(self.result_note.text())
        book.safe_dir(p)
        new_lock=self.lock_project(p)
        try:
            state=book.load(p)
            if getattr(self.m,"queue_managed",False):
                import shutil
                backup=p/"book.before-3.0.0.json"
                if not backup.exists() and not backup.is_symlink():shutil.copy2(p/book.PROJECT,backup)
        except BaseException:
            new_lock.unlock()
            raise
        if self.lock:
            self.lock.unlock()
        self.home,self.lock=p,new_lock
        old=self.loading
        self.loading=True
        try:
            self.name.setText(state["title"])
            self.source.setPlainText(state["source"])
            history=p/"History"/"before-filter.txt"
            self.undo_filter.setEnabled(history.is_file())
            report=p/"History"/"filter-report.txt"
            self.audit.setPlainText(report.read_text("utf8") if report.is_file() else "")
            self.fill(state["rows"])
            self.undo_rows.setEnabled((p/"History"/"before-edit.json").is_file())
            self.split_key=state.get("split_key","")
            self.restore_options(state["settings"])
            self.location.setText(str(p))
            if not getattr(self.m,"background30",False):self.prefs.setValue("last",str(p))
        finally:
            self.loading=old
            self.dirty=False
        self.load_list()
        self.update_status()

    def new(self):
        if self.m.worker or not self.flush():
            return False
        if self.lock:
            self.lock.unlock()
        self.home=self.lock=None
        self.prefs.remove("last")
        self.loading=True
        try:
            self.name.setText("user")
            self.audit.clear()
            self.undo_filter.setEnabled(False)
            self.shared.setChecked(True)
            self.source.clear()
            self.fill([])
            self.split_key=""
            self.copy_settings()
            self.location.setText("Chưa tạo dự án • Tự lưu khi xử lý")
        finally:
            self.loading=False
            self.dirty=False
        self.load_list()
        self.update_status()
        return True

    def import_txt(self):
        p,_=QFileDialog.getOpenFileName(self,"Nhập văn bản tiếng Việt",str(Path.home()),"Văn bản (*.txt)")
        if not p:
            return
        path=Path(p)
        if path.stat().st_size > book.MAX_SOURCE*4:
            raise ValueError("Tệp quá lớn. Chia sách thành nhiều chương.")
        raw=path.read_bytes()
        try:
            text=raw.decode("utf-16" if raw.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig")
        except UnicodeError as e:
            raise ValueError("Vui lòng lưu TXT ở UTF-8 hoặc UTF-16 có BOM để giữ dấu tiếng Việt.") from e
        if len(text)>book.MAX_SOURCE:
            raise ValueError("Văn bản quá lớn. Chia sách thành nhiều chương.")
        if not self.new():
            return
        from core.local229 import protect
        protect(path)
        self.name.setText(path.stem)
        self.source.setPlainText(text)
        self.save_clicked()

    def dictionary_dialog(self, is_book):
        from .dictionary30 import Dictionary
        dlg=Dictionary(self.m,is_book)
        dlg.exec()
        dlg.deleteLater()
        self.update_status()

    def export_txt(self):
        if not self.table.rowCount():raise ValueError("Bấm Process Transcript trước.")
        path,_=QFileDialog.getSaveFileName(self,"Xuất bảng TXT",str((self.home or Path.home())/"Doan_doc.txt"),"TXT (*.txt)")
        if not path:return
        target=Path(path)
        if target.suffix.lower()!=".txt":target=Path(path+".txt")
        if self.home and target.resolve()==(self.home/"source.txt").resolve():
            raise ValueError("Chọn tên khác để giữ văn bản nguồn.")
        cells=([self.table.item(i,c).text() for c in range(5)] for i in range(self.table.rowCount()))
        missing=pron.export_table(target,cells,self.dictionary.toPlainText())
        self.result_note.setText(str(target)+("\nUnknow • "+str(missing) if missing else ""))
        self.m.status.setText(self.result_note.text())

    def filter_text(self):
        from collections import Counter
        text=self.source.toPlainText()
        if not text.strip():raise ValueError("Nhập văn bản hoặc chọn tệp TXT trước.")
        result,notes=reader.clean(text)
        if notes:
            result,notes=review_changes(self,text,result,notes)
            if result is None:return
        summary=" • ".join(f"{k} × {v}" for k,v in Counter(n[1] for n in notes).items())
        report="\n".join([summary or "Không có dòng bị lọc"]+[f"{i} • {why} • {line}" for i,why,line in notes])
        self.audit.setPlainText(report)
        self.audit.show()
        if not result.strip() or result==text:return
        history=book.safe_dir(self.ensure_home(),"History")
        if not (history/"original.txt").exists():atomic(history/"original.txt",text)
        atomic(history/"before-filter.txt",text)
        atomic(history/"filter-report.txt",report)
        self.undo_filter.setEnabled(True)
        self.source.setPlainText(result)
        self.save_clicked()

    def restore_source(self):
        if not self.home or self.m.worker:return
        p=book.safe_dir(self.home,"History")/"before-source-change.json"
        if not p.is_file() or book.linked(p):return
        if not self.m.ask("Khôi phục văn bản và bảng trước khi sửa? Bản hiện tại sẽ được lưu trong History."):return
        previous=json.loads(p.read_text("utf8"))
        if not self.flush(True):return
        atomic(p.with_name("replaced-draft.json"),(self.home/book.PROJECT).read_text("utf8"))
        self.source.setPlainText(previous["source"])
        self.fill(previous["rows"])
        self.split_key=previous["split_key"]
        self.restore_options(previous["settings"])
        self.save_clicked()

    def undo_clean(self):
        p=book.safe_dir(self.home,"History")/"before-filter.txt"
        if p.is_file():
            atomic(p.with_name("after-filter.txt"),self.source.toPlainText())
            self.source.setPlainText(p.read_text("utf8"))
            self.save_clicked()
            p.unlink()
            self.undo_filter.setEnabled(False)

    def segment(self):
        text=self.source.toPlainText()
        if self.home and self.split_key and self.split_key!=book.source_key(text) and not self.flush(True):return
        rows,_=reader.split(text,False)
        if self.table.rowCount() and not self.m.ask("Phân đoạn lại từ văn bản nguồn? Các chỉnh sửa trong bảng hiện tại sẽ được lưu trong lịch sử."):
            return
        if self.table.rowCount():
            from core.subtitle_manager import atomic
            import json,time
            p=book.safe_dir(self.ensure_home(),"History")
            atomic(p/(str(time.time_ns())+".json"),json.dumps(self.rows(),ensure_ascii=False))
        if self.home:
            (book.safe_dir(self.home,"History")/"before-edit.json").unlink(missing_ok=True)
        self.fill(rows)
        self.split_key=book.source_key(text)
        try:pron.pending(text,self.dictionary.toPlainText(),[w for r in book.expand(rows) if r.get("lang")=="en" for w in pron.lookup(r["text"],self.dictionary.toPlainText())[1]])
        except (OSError,ValueError) as e:self.audit.setPlainText(str(e));self.audit.show()
        self.dirty=True
        self.save_clicked()

    def update_status(self):
        try:self.refresh_book()
        finally:self.bottom()

    def bottom(self,*_):
        m=self.m
        active=bool(getattr(m.worker,"book_marker",None))
        pending=not m.worker and m.tabs.currentIndex()==m.book_index and not self.resume_button.isHidden()
        m.book_retry.setVisible(pending)
        m.book_cancel.setVisible(active or pending)
        if pending:m.book_cancel.setEnabled(True)

    def refresh_book(self):
        self.restore_draft.setVisible(bool(self.home and (self.home/"History"/"before-source-change.json").is_file()))
        self.count.setText(f"{self.table.rowCount()} đoạn • "+(
            "Văn bản đã đổi; cần Process Transcript" if self.table.rowCount() and self.split_key!=book.source_key(self.source.toPlainText())
            else "Tối đa 15 chữ/đoạn"))
        self.last_output=None
        self.resume_button.hide()
        self.cancel_button.hide()
        self.start_button.setEnabled(bool(self.table.rowCount()))
        self.export_button.setEnabled(bool(self.table.rowCount()))
        if self.home and self.table.rowCount():
            try:
                rows=self.checked_rows()
                state=book.read_run(self.home,rows,self.book_settings())
                status=state.get("status")
                if status=="complete":
                    name=state.get("output","")
                    p=self.home/name
                    if not p.exists():p=self.home/"Output"/name
                    if name and Path(name).name==name and p.is_file() and not book.linked(p):
                        self.last_output=p
                        self.result_note.setText("Đã xuất • "+p.name+(f" • Bỏ qua {len(state['skipped'])} đoạn EN" if state.get("skipped") else ""))
                        return
                if status in ("generating","merging","stopped","error"):
                    self.resume_button.show()
                    self.cancel_button.show()
                    self.result_note.setText(f"Lượt đang dở • {state.get('ready',0)}/{len(rows)} đoạn ở lần lưu gần nhất. Tiếp tục sẽ kiểm tra lại đệm.")
                    return
                self.result_note.setText("Sẵn sàng • Chỉ tạo những đoạn chưa có trong bộ nhớ đệm.")
            except (OSError,ValueError,TypeError,KeyError) as e:
                self.result_note.setText(str(e))
        else:
            self.result_note.setText("Nhập văn bản, Process Transcript, chọn giọng rồi Tạo giọng AI và xuất.")

    def consent(self, settings, rows):
        if getattr(self.m,"background30",False) and self.m.cfg.get("book_consent310") and settings["backend"] not in ("Azure","Google"):return True
        if any(r.get("lang")=="en" for r in rows) and settings["english"]!=reader.ENGLISH[0]:
            if not self.m.ask("Edge TTS • Cho phép gửi các đoạn EN qua Internet?"):return False
        if all(r.get("lang")=="en" for r in rows):return True
        kind=settings["backend"]
        if kind in ("VieNeu-TTS","Piper","Local API"):
            return True
        if kind in ("Azure","Google"):
            if not settings["price"]:
                raise ValueError("Nhập đơn giá trước khi dùng TTS trả phí.")
            from tts.pronunciation import prepare
            upper=sum(len(prepare(r["text"],settings["dict"])) for r in rows)
            msg=f"{kind} • tối đa {upper} ký tự • ước tính tối đa {upper*settings['price']/1e6:.6f} USD trước khi tính bộ đệm."
        else:
            msg="Edge TTS sử dụng Internet."
        return self.m.ask(msg+"\nCho phép gửi các đoạn chưa có âm thanh tới dịch vụ đã chọn?")

    def credentials(self, settings):
        secret=self.m.studio.secret()
        if settings["backend"]=="Azure" and not secret["key"]:
            raise ValueError("Nhập khóa Azure trong Giọng AI.")
        if settings["backend"]=="Google" and not secret["google"]:
            raise ValueError("Chọn JSON Google trong Giọng AI.")
        return secret

    def preflight(self,rows):
        if self.voice.currentText()==reader.ENGLISH[0] and any(r.get("lang")!="en" for r in rows):
            from core.reader28 import require_english
            try:require_english()
            except ValueError:return self.install_en(False)
        if self.english.currentIndex()!=0 or not any(r.get("lang")=="en" for r in rows):return True
        model=DATA/"English"/"en_US-lessac-medium.onnx"
        if all(p.is_file() and p.stat().st_size for p in (model,model.with_suffix(".onnx.json"))):return True
        if self.home:
            tasks,_=book.cached_tasks(self.home,[r for r in rows if r.get("lang")=="en"],self.book_settings())
            if all(book.valid(p) for p,_,o in tasks if o["voice"]==reader.ENGLISH[0]):return True
        if self.install_en(False):return True
        if self.m.ask("Thiếu Piper English. Dùng giọng Việt đã chọn để đọc cả tiếng Anh? Phát âm có thể khác. Chọn Không để cài giọng Anh hoặc chọn Edge TTS trong Giọng AI."):
            self.english.setCurrentText(pron.FALLBACK)
            return True
        self.m.tabs.setCurrentIndex(3)
        return False

    def start(self,export_only=False,resuming=None):
        if self.m.worker:
            return
        if self.shared.isChecked() and not export_only and (resuming is False or (resuming is None and self.resume_button.isHidden())):self.copy_settings()
        rows=self.checked_rows()
        if not export_only and not self.preflight(rows):return
        rows=self.checked_rows()
        options=self.book_settings()
        book.validate_options(options,rows)
        if not self.flush(True):
            raise ValueError(self.result_note.text())
        root=self.home
        name=self.name.text()
        if not export_only and not self.consent(options,rows):
            return
        secret={} if export_only or all(r.get("lang")=="en" for r in rows) else self.credentials(options)
        def work(j):
            # Book caches must not enter the film's session cleanup inventory.
            j.generated_files={}
            j.book_price=self.price_snapshot
            j.project_root=None
            return book.synthesize(root,name,rows,options,secret,j,self.m.stats,export_only)
        def done(path):
            self.last_output=path
            skipped=book.read_run(root,rows,options).get("skipped",[])
            note=f" • Bỏ qua {len(skipped)} đoạn EN • {path.name}.skipped.txt" if skipped else ""
            self.result_note.setText("Đã xuất • "+str(path)+note)
            self.m.status.setText("Đọc sách hoàn tất • "+path.name+note)
            if self.m.storage.release.isChecked():
                from core.performance18 import release
                release()
            if self.auto_clean.isChecked() and not skipped and options["backend"] not in ("Azure","Google"):
                try:self.cleanup(True)
                except (OSError,ValueError):self.m.status.setText("Đã xuất sách. Chưa dọn hết đệm giọng.")
        self.price_snapshot=options["price"]
        self.resume_button.hide()
        self.m.run(work,done,no_retry=True,book_backend=options["backend"])
        self.m.worker.book_page=self
        self.m.worker.book_marker=book.run_path(root,rows,options)
        self.m.book_cancel.setEnabled(True)
        self.m.book_cancel.show()
        self.result_note.setText("Đang đọc sách • Tạm dừng để giữ các đoạn đã hoàn tất.")

    def preview(self):
        if self.m.worker:
            return
        self.checked_rows()
        if self.shared.isChecked() and self.resume_button.isHidden():self.copy_settings()
        selected=self.route310([self.rows()[max(0,self.table.currentRow())]])
        if not self.preflight(pron.spoken_rows(selected,self.book_settings())):return
        self.preview_rows(selected)

    def preview_rows(self,selected,settings=None):
        settings=settings or self.book_settings()
        rows=pron.spoken_rows(selected,settings)
        book.validate_options(settings,rows)
        if not self.flush(True):raise ValueError(self.result_note.text())
        root=self.home or book.safe_dir(DATA/"Studio21","Preview")
        if not self.consent(settings,rows):return
        secret={} if all(r.get("lang")=="en" for r in rows) else self.credentials(settings)
        def work(j):
            from core.reader28 import generate_ordered as generate
            j.generated_files={}
            j.book_price=self.price_snapshot
            j.project_root=None
            tasks,q=book.cached_tasks(root,rows,settings,j)
            paths=generate(tasks,secret,j,self.m.stats,q["chars"],set())
            if len(paths)==1:return paths[0]
            return book.join_audio(paths,rows,dict(settings,format="wav"),book.safe_dir(root,"Preview"),"Preview",j)
        self.price_snapshot=settings["price"]
        self.m.run(work,self.m.play,no_retry=True)
        self.m.worker.book_page=self

    def cancel_active(self):
        w=self.m.worker
        if not w:return self.discard()
        if not getattr(w,"book_marker",None):return
        if self.m.ask("Hủy lượt đọc này? Giữ văn bản và âm thanh đã tạo."):
            if self.m.worker is w:
                w.cancel_book=True
                self.m.book_cancel.setEnabled(False)
                self.m.cancel()

    def discard(self):
        if self.m.worker or not self.home:
            return
        rows=self.checked_rows()
        p=book.run_path(self.home,rows,self.book_settings())
        if p.is_file() and self.m.ask("Hủy mốc lượt đọc hiện tại? Các đoạn đã tạo, văn bản và bản xuất vẫn được giữ để có thể tái sử dụng."):
            if book.linked(p):
                raise ValueError("Mốc sách là liên kết.")
            book.cancel_run(p)
            self.m.status.setText("Đã hủy lượt đọc.")
            self.m.bar.setValue(0)
            self.m.details.hide()
            self.update_status()

    def job_finished(self,worker):
        if getattr(worker,"cancel_book",False) and worker.error:
            book.cancel_run(worker.book_marker)
            self.m.status.setText("Đã hủy lượt đọc.")
            self.m.details.hide()
            self.m.bar.setValue(0)
        self.update_status()
        if worker.error:
            self.result_note.setText(self.result_note.text()+"\nCác đoạn đã lưu được dùng lại khi tạo/tiếp tục sách.")

    def open_output(self):
        if self.home:
            folder(self.last_output.parent if self.last_output else self.home)
        else:
            raise ValueError("Chưa có dự án sách.")

    def play_output(self):
        if self.last_output and self.last_output.is_file():
            self.m.play(self.last_output)
        else:
            raise ValueError("Chưa có bản xuất với cấu hình này.")

    def release(self):
        self.timer.stop()
        if self.lock:
            self.lock.unlock()
            self.lock=None


def install(m):
    m.book = Book(m)
    scroll=QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setWidget(m.book)
    m.book_index=m.tabs.addTab(scroll,"Đọc sách")
    m.tabs.currentChanged.connect(m.book.bottom)
    m.tabs.currentChanged.connect(lambda i:m.player.setVisible(i not in (6,m.property_index,m.book_index)))

def review_changes(parent,text,result,notes):
    d=QDialog(parent)
    d.setWindowTitle("Duyệt thay đổi trước khi lọc")
    d.resize(1040,560)
    layout=QVBoxLayout(d)
    lines=text.splitlines()
    proposals={}
    for n,reason,detail in notes:
        item=proposals.setdefault(n,[[],lines[n-1]])
        item[0].append(reason)
        item[1]=detail.removeprefix(lines[n-1].strip()+" → ") if reason=="Chỉnh" else detail if reason=="Nối dòng" else ""
    layout.addWidget(label(f"{len(proposals)} dòng • Bỏ chọn để giữ nguyên. Nhấp đúp cột Sau để sửa. Ô trống sẽ xóa dòng."))
    table=QTableWidget(len(proposals),4)
    table.setHorizontalHeaderLabels(["Dòng","Lý do","Trước","Sau"])
    for c in [2,3]:table.horizontalHeader().setSectionResizeMode(c,QHeaderView.Stretch)
    table.setColumnWidth(1,200)
    for i,(n,(reasons,after)) in enumerate(proposals.items()):
        for c,value in enumerate([str(n),", ".join(reasons),lines[n-1],after]):
            cell=QTableWidgetItem(value)
            cell.setToolTip(value)
            if c!=3:cell.setFlags(cell.flags() & ~Qt.ItemIsEditable)
            if not c:cell.setCheckState(Qt.Checked)
            table.setItem(i,c,cell)
    layout.addWidget(table)
    def mark(state):
        for i in range(table.rowCount()):table.item(i,0).setCheckState(state)
    row(layout,btn("Chọn hết",lambda:mark(Qt.Checked)),btn("Bỏ chọn",lambda:mark(Qt.Unchecked)),btn("Hủy",d.reject),btn("Áp dụng",d.accept,True))
    if not d.exec():return None,[]
    chosen={n:table.item(i,3).text() for i,n in enumerate(proposals) if table.item(i,0).checkState()==Qt.Checked}
    if chosen=={n:v[1] for n,v in proposals.items()}:return result,notes
    out=[];applied=[]
    for n,line in enumerate(lines,1):
        if n not in chosen:
            out.append(line)
            continue
        reasons=proposals[n][0]
        value=chosen[n]
        applied.append((n,", ".join(reasons),line+" → "+value))
        if not value:continue
        if "Nối dòng" in reasons and out and out[-1]:out[-1]+=" "+value
        else:out.append(value)
    return "\n".join(out) if chosen else text,applied
