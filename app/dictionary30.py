from .widgets import *
from PySide6.QtCore import QObject,QEvent
from PySide6.QtWidgets import QDialog,QAbstractSpinBox,QAbstractSlider,QScrollBar,QAbstractScrollArea
from tts import pronunciation as pr
from core.subtitle_manager import atomic
from .appearance28 import TEXT

TEXT.update(dict(zip(
    "Lọc văn bản|Hoàn tác lọc|Xuất bảng TXT|Cập nhật ký tự đọc tiếng|Giọng Anh • Đọc sách|Đọc tiếng Anh bằng giọng Việt|Tiếp tục đọc|Hủy lượt đọc".split("|"),
    "Filter text|Undo filter|Export table TXT|Edit pronunciations|English voice • Audiobook|Read English with Vietnamese voice|Resume book|Cancel book".split("|"))))
TEXT["Thiếu Piper English. Dùng giọng Việt đã chọn để đọc cả tiếng Anh? Phát âm có thể khác. Chọn Không để cài giọng Anh hoặc chọn Edge TTS trong Giọng AI."]="Piper English is missing. Use the selected Vietnamese voice for English too? Pronunciation may differ. Choose No to install Piper English or select Edge TTS under AI Voice."


class Wheel(QObject):
    def eventFilter(self,w,e):
        if e.type()!=QEvent.Wheel or not isinstance(w,QWidget):return False
        if isinstance(w,QLineEdit):w=w.parentWidget()
        if not isinstance(w,(QComboBox,QAbstractSpinBox,QAbstractSlider)) or isinstance(w,QScrollBar):return False
        if isinstance(w,QComboBox) and w.view().isVisible():return False
        ancestor=w.parentWidget()
        while ancestor:
            if isinstance(ancestor,QAbstractScrollArea):
                QApplication.sendEvent(ancestor.viewport(),e.clone())
                break
            ancestor=ancestor.parentWidget()
        e.accept()
        return True


class Dictionary(QDialog):
    def __init__(self,m,is_book):
        super().__init__(m)
        self.m=m
        self.book=is_book
        self.original=pr.read()
        self.legacy=(m.book if is_book else m.studio).dictionary.toPlainText()
        tr=self.tr30=lambda vi,en:en if m.appearance.en else vi
        self.setWindowTitle(tr("Cập nhật ký tự đọc tiếng","Edit pronunciations"))
        self.resize(820,570)
        box=QVBoxLayout(self)
        box.addWidget(label(str(pr.file())))
        box.addWidget(label(tr("AI = ây ai   •   Welcome = queo com   •   Thêm (?i) trước từ để bỏ phân biệt hoa thường.",
                            "AI = ây ai   •   Welcome = queo com   •   Prefix with (?i) to ignore case.")))
        self.search=QLineEdit()
        self.search.setPlaceholderText(tr("Tìm từ hoặc cách đọc","Search words or pronunciations"))
        box.addWidget(self.search)
        self.table=QTableWidget(0,2)
        self.table.setHorizontalHeaderLabels([tr("Từ / cụm từ","Word / phrase"),tr("Cách đọc","Pronunciation")])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        box.addWidget(self.table)
        self.search.textChanged.connect(self.find)
        row(box,btn(tr("Thêm","Add"),self.add),btn(tr("Xóa","Delete"),self.remove),
            btn(tr("Nghe thử","Preview"),self.listen),btn(tr("Nhập TXT","Import TXT"),self.import_file),
            btn(tr("Xuất TXT","Export TXT"),self.export_file))
        row(box,btn(tr("Mở thư mục","Open folder"),lambda:folder(pr.ROOT)),
            btn(tr("Khôi phục bản trước","Restore backup"),self.restore),
            btn(tr("Nhập từ dự án","Import legacy rules"),lambda:self.populate(self.legacy,True)))
        self.pending=combo([])
        self.pending.setMinimumWidth(130)
        self.proposed=QLineEdit()
        self.proposed.setPlaceholderText(tr("Nhập hoặc sửa đề xuất","Type or edit suggestion"))
        self.guesses={}
        self.pending.currentTextChanged.connect(lambda k:self.proposed.setText(self.guesses.get(k,"")))
        row(box,btn(tr("Phát hiện từ mới","Detect words"),self.detect),self.pending,self.proposed)
        row(box,btn(tr("AI đề xuất cách đọc","Local AI suggestions"),self.ai),
            btn(tr("Duyệt và cập nhật","Approve and update"),self.approve))
        self.note=label(tr("Chọn Thêm rồi nhấp đúp vào ô để sửa. Đề xuất chỉ áp dụng khi duyệt.",
                           "Add a row and double-click a cell to edit. Suggestions require approval."))
        box.addWidget(self.note)
        row(box,btn(tr("Đóng","Close"),self.reject),btn(tr("Lưu và áp dụng","Save and apply"),self.commit,True))
        self.populate(self.original)
        self.pending.addItems(pr.pending(legacy=self.legacy) if self.valid_original() else [])

    def valid_original(self):
        try:pr.parse(self.original);return True
        except ValueError as e:self.note.setText(str(e));return False

    def find(self,s):
        for i in range(self.table.rowCount()):
            self.table.setRowHidden(i,not any(s.casefold() in self.table.item(i,j).text().casefold() for j in range(2)))

    def add(self,key="",value=""):
        self.search.clear()
        i=self.table.rowCount()
        self.table.insertRow(i)
        for j,t in enumerate((key,value)):self.table.setItem(i,j,QTableWidgetItem(t))
        self.table.setCurrentCell(i,0)
        if not key:self.table.editItem(self.table.item(i,0))

    def remove(self):
        for i in sorted({x.row() for x in self.table.selectedItems() if not self.table.isRowHidden(x.row())},reverse=True):
            self.table.removeRow(i)

    def populate(self,text,merge=False):
        if not merge:
            self.table.setRowCount(0)
            self.comments=[x for x in text.splitlines() if x.lstrip().startswith("#")]
        for line in text.splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                k,_,v=line.partition("=")
                self.add(k.strip(),v.strip())

    def content(self):
        lines=self.comments[:]
        for i in range(self.table.rowCount()):
            k,v=[self.table.item(i,j).text().strip() for j in range(2)]
            if k.startswith("#") or "=" in k or any(c in k+v for c in "\r\n"):raise ValueError("AI = ây ai")
            lines.append(f"{k} = {v}")
        text="\n".join(lines)+"\n"
        pr.parse(text)
        return text

    def import_file(self):
        p,_=QFileDialog.getOpenFileName(self,"TXT","","TXT (*.txt)")
        if p:self.populate(Path(p).read_text("utf-8-sig"),True)

    def export_file(self):
        p,_=QFileDialog.getSaveFileName(self,"TXT","dictionary.txt","TXT (*.txt)")
        if p:
            if Path(p).resolve()==pr.file().resolve():return self.commit()
            atomic(Path(p),self.content())

    def restore(self):
        p=pr.ROOT/"pronunciation.bak"
        if p.is_file():self.populate(p.read_text("utf8"))
        else:self.note.setText(self.tr30("Chưa có bản sao","No backup yet"))

    def commit(self):
        try:
            text=self.content()
            pr.save(text,self.original)
            self.original=text
            pr.pending()
        except (OSError,ValueError) as e:
            self.note.setText(str(e))
            return False
        self.note.setText(self.tr30("Đã lưu và áp dụng","Saved and applied"))
        return True

    def detect(self):
        text=self.m.book.source.toPlainText() if self.book else " ".join(x["text"] for x in self.m.editor.rows())
        self.pending.clear()
        self.pending.addItems(pr.pending(text,self.legacy))
        self.note.setText(str(self.pending.count())+self.tr30(" từ cần xem lại"," words to review"))

    def ai(self):
        if self.m.worker:return
        if not self.pending.count():self.detect()
        words=[self.pending.itemText(i) for i in range(self.pending.count())]
        if not words:return
        def done(data):
            self.guesses.update(data)
            self.proposed.setText(data.get(self.pending.currentText(),""))
            self.note.setText(self.tr30("Kiểm tra từng đề xuất trước khi duyệt.","Review suggestions before approving."))
        def work(job):
            result={}
            for pos in range(0,len(words),24):
                job.check()
                job.report(pos/len(words),"Qwen • "+str(pos)+"/"+str(len(words)))
                result.update(pr.suggest(words[pos:pos+24],job))
            atomic(pr.ROOT/"suggestions_ai.txt","".join(f"{k} = {v}\n" for k,v in result.items()))
            return result
        self.m.run(work,done,no_retry=True)

    def approve(self):
        k,v=self.pending.currentText(),self.proposed.text().strip()
        if k and v:
            self.add(k,v)
            if self.commit():self.pending.removeItem(self.pending.currentIndex())

    def listen(self):
        if self.m.worker:return
        i=self.table.currentRow()
        if i<0:return
        text=self.table.item(i,1).text().strip()
        if not text:return
        settings=self.m.book.book_settings()
        if not self.book or self.m.book.shared.isChecked():
            c=self.m.studio.cfg()
            settings.update(c,voice=c["voices"]["A"])
        settings["dict"]=""
        self.m.book.preview_rows([dict(text=text,pause="paragraph")],settings)

    def reject(self):
        if self.m.worker:
            self.m.cancel()
            return
        super().reject()
