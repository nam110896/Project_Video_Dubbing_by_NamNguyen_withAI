"""Keep model indices chronological. Only reorder visual header sections."""
import re
from PySide6.QtWidgets import QDialog,QSpinBox
from .widgets import *
from core.subtitle_manager import atomic,seconds,stamp
from config.settings import DATA

def install(e):
    e.order35=None
    e.limit35=combo(["Tất cả OCR","Dưới 50%","Dưới 70%","Dưới 80%","Dưới 90%","Tùy chỉnh"])
    e.percent35=QSpinBox()
    e.percent35.setRange(1,100)
    e.percent35.setSuffix("%")
    e.percent35.setValue(80)
    e.percent35.hide()
    e.limit35.currentIndexChanged.connect(lambda i:(e.percent35.setVisible(i==5),e.search()))
    e.percent35.valueChanged.connect(e.search)
    h=e.table.horizontalHeader()
    h.setSectionsClickable(True)
    h.sectionClicked.connect(lambda col:sort_view(e,col))
    row(e.box,e.limit35,e.percent35,btn("Khôi phục Timeline",lambda:sort_view(e,None)))

def visible(e,i):
    limit=(101,50,70,80,90,e.percent35.value())[e.limit35.currentIndex()]
    return e.table.item(i,4).data(Qt.UserRole)<limit/100

def sort_view(e,col,again=False):
    if col not in (None,0,1,2,4):return
    t=e.table
    desc=(e.order35==(col,False)) if not again else bool(e.order35 and e.order35[1])
    e.order35=None if col is None else (col,desc)
    h=t.horizontalHeader()
    h.setSortIndicatorShown(col is not None)
    if col is not None:h.setSortIndicator(col,Qt.DescendingOrder if desc else Qt.AscendingOrder)
    def key(i):
        if col is None:return i
        item=t.item(i,col)
        if col==4:return item.data(Qt.UserRole)
        if col==0:return int(item.text())
        try:return seconds(item.text())
        except ValueError:return float('inf')
    indices=sorted(range(t.rowCount()),key=key,reverse=desc)
    v=t.verticalHeader()
    t.setUpdatesEnabled(False)
    try:
        for pos,i in enumerate(indices):
            old=v.visualIndex(i)
            if old!=pos:v.moveSection(old,pos)
    finally:t.setUpdatesEnabled(True)
    t.scrollToTop()

def open_replace(e):
    d=Replace(e)
    d.exec()
    d.deleteLater()

def rules(text):
    pairs={}
    for i,line in enumerate(text.splitlines(),1):
        if not line.strip() or line.lstrip().startswith("#"):continue
        a,sep,b=line.partition("=")
        if not sep or not a.strip():raise ValueError(f"Kiểm tra dòng {i} trong TXT.")
        a,b=a.strip(),b.strip()
        if a in pairs and pairs[a]!=b:raise ValueError("Trùng quy tắc • "+a)
        pairs[a]=b
    if not pairs:raise ValueError("Chưa có quy tắc.")
    return pairs

def pattern(pairs,case,whole):
    mapping={}
    for a,b in pairs.items():
        key=a if case else a.casefold()
        if key in mapping and mapping[key]!=b:raise ValueError("Quy tắc mâu thuẫn • "+a)
        mapping[key]=b
    body="|".join(map(re.escape,sorted(pairs,key=len,reverse=True)))
    if whole:body=r"(?<!\w)(?:"+body+r")(?!\w)"
    rx=re.compile(body,0 if case else re.I)
    return rx,lambda m:mapping.get(m[0] if case else m[0].casefold(),m[0])

class Replace(QDialog):
    def __init__(self,e):
        super().__init__(e)
        self.e=e
        self.setWindowTitle("Tìm và thay thế")
        self.resize(910,590)
        self.saved=DATA/"Dictionary"/"ocr_replacements.txt"
        self.rows=e.rows()
        self.selected=set(e.selected())
        self.visible={i for i in range(len(self.rows)) if not e.table.isRowHidden(i)}
        box=QVBoxLayout(self)
        self.key=QLineEdit(e.find.text())
        self.value=QLineEdit()
        self.key.setPlaceholderText("Tìm kiếm")
        self.value.setPlaceholderText("Thay bằng")
        self.scope=combo(["Toàn bộ transcript","Dòng đang hiện","Dòng đã chọn"])
        if self.selected:self.scope.setCurrentIndex(2)
        row(box,self.key,btn("Tìm tất cả",self.preview,True),btn("Tìm tiếp",self.next),self.scope)
        self.single=btn("Thay một",self.one)
        self.all_checked=btn("Thay tất cả đã tích",self.apply,True)
        row(box,self.value,self.single,self.all_checked)
        self.key.returnPressed.connect(self.next)
        self.case=QCheckBox("Phân biệt hoa thường")
        self.whole=QCheckBox("Nguyên từ")
        self.batch=QCheckBox("Dùng danh sách TXT")
        row(box,self.case,self.whole,self.batch)
        self.listing=QPlainTextEdit()
        self.listing.setPlaceholderText("Mỗi dòng một cặp, ví dụ toup 123 = soup cua")
        self.listing.setMaximumHeight(92)
        box.addWidget(self.listing)
        if self.saved.is_file():self.listing.setPlainText(self.saved.read_text("utf-8-sig"))
        row(box,btn("Nhập TXT",self.load),btn("Thêm cặp",self.append),btn("Lưu từ điển",self.save))
        self.note=label("Xem trước để kiểm tra từng thay đổi.")
        box.addWidget(self.note)
        self.t=QTableWidget(0,4)
        self.t.setHorizontalHeaderLabels(["STT","Bắt đầu","Bản gốc","Sau thay thế"])
        self.t.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.t.horizontalHeader().setSectionResizeMode(2,QHeaderView.Stretch)
        self.t.horizontalHeader().setSectionResizeMode(3,QHeaderView.Stretch)
        box.addWidget(self.t)
        row(box,btn("Hoàn tác",self.undo),btn("Đóng",self.reject))
        self.t.setSelectionMode(QAbstractItemView.SingleSelection)
        self.t.cellClicked.connect(self.pick)
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)
        self.original=self.rows
        self.changed=False
        for signal in [self.key.textChanged,self.listing.textChanged,self.scope.currentIndexChanged,self.case.toggled,self.whole.toggled,self.batch.toggled]:
            signal.connect(self.clear)
        self.value.textChanged.connect(self.update_preview)
        self.clear()

    def update_preview(self,*_):
        if self.results and not self.batch.isChecked():
            previous=self.cursor317
            unchecked=self.unchecked()
            self.preview()
            self.restore_checks(unchecked)
            if 0<=previous<len(self.hits):
                self.show_hit(previous)

    def unchecked(self):
        return {i for n,(i,_) in enumerate(self.results) if self.t.item(n,0).checkState()!=Qt.Checked}

    def restore_checks(self,unchecked):
        for n,(i,_) in enumerate(self.results):
            if i in unchecked:self.t.item(n,0).setCheckState(Qt.Unchecked)

    def clear(self,*_):
        self.t.setRowCount(0)
        self.results=[]
        self.hits=[]
        self.cursor317=-1
        self.single.setEnabled(False)
        self.all_checked.setEnabled(False)
        self.note.setText("Tìm trước, sau đó chọn thay một vị trí hoặc các dòng đã tích.")
    def load(self):
        path=QFileDialog.getOpenFileName(self,"Nhập TXT","","TXT (*.txt)")[0]
        if path:
            try:
                s=Path(path).read_text("utf-8-sig")
                rules(s)
                self.listing.setPlainText(s)
                self.batch.setChecked(True)
            except (ValueError,OSError) as exc:self.note.setText(str(exc))
    def append(self):
        if self.key.text().strip() and "=" not in self.key.text():
            self.listing.appendPlainText(self.key.text()+" = "+self.value.text())
            self.batch.setChecked(True)
    def save(self):
        try:
            raw=self.listing.toPlainText()
            rules(raw)
            if self.saved.exists() and not self.e.m.ask("Ghi đè từ điển OCR đã lưu?"):return
            atomic(self.saved,raw)
            self.note.setText(str(self.saved))
        except (ValueError,OSError) as exc:self.note.setText(str(exc))
    def preview(self):
        self.clear()
        try:
            pairs=rules(self.listing.toPlainText()) if self.batch.isChecked() else {self.key.text():self.value.text()}
            if "" in pairs:raise ValueError("Nhập từ cần tìm.")
            self.rx,self.sub=pattern(pairs,self.case.isChecked(),self.whole.isChecked())
        except ValueError as exc:
            self.note.setText(str(exc))
            return
        scope=(range(len(self.rows)),self.visible,self.selected)[self.scope.currentIndex()]
        total=0
        for i in sorted(scope):
            old=self.rows[i]["text"]
            new,count=self.rx.subn(self.sub,old)
            if not count:continue
            self.hits.extend((len(self.results),m.start(),m.end()) for m in self.rx.finditer(old))
            total+=count
            self.results.append((i,new))
        self.t.setRowCount(len(self.results))
        for n,(i,new) in enumerate(self.results):
            r=self.rows[i]
            for col,s in enumerate([str(i+1),stamp(r["start"]),r["text"],new]):
                item=QTableWidgetItem(s)
                item.setFlags(item.flags()&~Qt.ItemIsEditable)
                if col==0:item.setCheckState(Qt.Checked)
                self.t.setItem(n,col,item)
        self.single.setEnabled(bool(total))
        self.all_checked.setEnabled(bool(total))
        self.note.setText(f"{total} vị trí • {len(self.results)} dòng. Bỏ tích để giữ nguyên.")
    def pick(self,n,col):
        if self.hits:
            self.show_hit(next(k for k,hit in enumerate(self.hits) if hit[0]==n))

    def show_hit(self,k):
        self.cursor317=k
        n,a,b=self.hits[k]
        i=self.results[n][0]
        self.t.selectRow(n)
        self.t.scrollToItem(self.t.item(n,2))
        self.note.setText(f"{k+1}/{len(self.hits)}  •  STT {i+1}  •  {a+1}–{b}  •  {self.rows[i]['text'][a:b]}")

    def next(self):
        if not self.hits:self.preview()
        if self.hits:self.show_hit((self.cursor317+1)%len(self.hits))

    def one(self):
        if not self.hits:
            self.next()
            return
        if self.cursor317<0:self.show_hit(0)
        n,a,b=self.hits[self.cursor317]
        i=self.results[n][0]
        old=self.rows[i]["text"]
        match=self.rx.match(old,a)
        if not match or match.end()!=b:return
        replacement=self.sub(match)
        unchecked=self.unchecked()
        if not self.commit({i:old[:a]+replacement+old[b:]}):return
        self.preview()
        self.restore_checks(unchecked)
        # Resume beyond the inserted text, including when the replacement contains the key.
        for k,(row,start,_) in enumerate(self.hits):
            if (self.results[row][0],start)>=(i,a+len(replacement)):
                self.show_hit(k)
                break
        else:
            self.single.setEnabled(False)
            self.note.setText("Đã đến cuối. Nhấn Tìm tiếp để bắt đầu lại.")

    def apply(self):
        if not self.results:self.preview();return
        self.commit({i:new for n,(i,new) in enumerate(self.results) if self.t.item(n,0).checkState()==Qt.Checked})
    def commit(self,changes):
        if any(not t.strip() for t in changes.values()):
            self.note.setText("Lời thoại sẽ trống. Bỏ tích dòng đó hoặc dùng Xóa.")
            return
        changes={i:v for i,v in changes.items() if v!=self.rows[i]["text"]}
        if not changes:return
        edited=[dict(r,text=changes[i],status="ocr") if i in changes else r for i,r in enumerate(self.rows)]
        return self.write(edited,True)
    def write(self,edited,changed):
        self.e.fill(edited)
        if not self.e.m.workspace.flush(True):
            self.e.fill(self.rows)
            self.note.setText(self.e.m.status.text())
            return
        self.rows=self.e.rows()
        self.changed=changed
        self.e.snapshot=self.original if changed else None
        self.e.undo_button.setEnabled(changed)
        self.clear()
        self.note.setText("Đã lưu thay đổi." if changed else "Đã hoàn tác.")
        return True
    def undo(self):
        if self.changed:self.write(self.original,False)
