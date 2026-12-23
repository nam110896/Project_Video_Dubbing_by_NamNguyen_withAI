"""Keep model indices chronological. Only reorder visual header sections."""
import re
import unicodedata
from PySide6.QtWidgets import QDialog,QSpinBox,QMenu,QTextEdit
from PySide6.QtGui import QTextCursor
from .widgets import *
from core.subtitle_manager import atomic,seconds,stamp
from config.settings import DATA

EMPTY="(hết chữ, dòng sẽ bị xóa)"
LIMITS=["Tất cả OCR","Dưới 50%","Dưới 70%","Dưới 80%","Dưới 90%","Tùy chỉnh"]

def install(e):
    e.order35=None
    # State of the OCR confidence filter. It is set from the OCR header menu and
    # announced beside the row count, so it can never hide rows silently.
    e.limit35=combo(LIMITS)
    e.percent35=QSpinBox()
    e.percent35.setRange(1,100)
    e.percent35.setValue(80)
    for w in (e.limit35,e.percent35):
        w.setParent(e)
        w.hide()
    e.limit35.currentIndexChanged.connect(e.search)
    e.percent35.valueChanged.connect(e.search)
    e.filter_note=label("")
    e.clear_filter=btn("Bỏ lọc",lambda:clear_filters(e))
    e.edited_note=label("")
    e.edited_button=btn("Hiện dòng vừa sửa",lambda:reveal(e))
    e.edited_ids=[]
    for w in (e.filter_note,e.clear_filter,e.edited_note,e.edited_button):w.hide()
    h=e.table.horizontalHeader()
    h.setSectionsClickable(True)
    h.sectionClicked.connect(lambda col:sort_view(e,col))
    h.setContextMenuPolicy(Qt.CustomContextMenu)
    h.customContextMenuRequested.connect(
        lambda at:header_menu(e,h.logicalIndexAt(at)).exec(h.mapToGlobal(at)))
    for col,tip in ((0,"Nhấp để về thứ tự thời gian"),(1,"Nhấp để về thứ tự thời gian"),
                    (4,"Nhấp để sắp xếp. Nhấp chuột phải để lọc theo độ tin cậy.")):
        e.table.horizontalHeaderItem(col).setToolTip(tip)

def say(e,text):
    """Text in the chosen interface language, for parts the live translator does not reach."""
    from .appearance28 import translate
    return translate(text) if getattr(getattr(e.m,"appearance",None),"en",False) else text

def header_menu(e,col):
    menu=QMenu(e)
    menu.setAttribute(Qt.WA_DeleteOnClose)
    def add(text,func,checked=None):
        action=menu.addAction(say(e,text))
        if checked is not None:
            action.setCheckable(True)
            action.setChecked(checked)
        action.triggered.connect(lambda *_:func())
    if col==4:
        for i,text in enumerate(LIMITS):
            add(text,lambda i=i:choose_limit(e,i),e.limit35.currentIndex()==i)
        menu.addSeparator()
    add("Về thứ tự thời gian",lambda:sort_view(e,None))
    return menu

def choose_limit(e,i):
    if i==5:
        value,ok=QInputDialog.getInt(e,say(e,"Lọc theo OCR"),say(e,"Hiện dòng có độ tin cậy dưới (%)"),e.percent35.value(),1,100)
        if not ok:return
        e.percent35.setValue(value)
    e.limit35.setCurrentIndex(i)

def threshold(e):
    return (101,50,70,80,90,e.percent35.value())[e.limit35.currentIndex()]

def visible(e,i):
    return e.table.item(i,4).data(Qt.UserRole)<threshold(e)/100

def show_filter(e):
    """Say which filters are on, and whether the row just edited is hidden by them."""
    parts=[]
    if e.find.text():parts.append(f"“{e.find.text()}”")
    if e.limit35.currentIndex():parts.append(f"OCR < {threshold(e)}%")
    e.filter_note.setText("Đang lọc: "+" + ".join(parts) if parts else "")
    e.filter_note.setVisible(bool(parts))
    e.clear_filter.setVisible(bool(parts))
    hidden=hidden_edits(e)
    e.edited_note.setText(f"Đã sửa, {len(hidden)} dòng đang bị ẩn bởi bộ lọc" if hidden else "")
    e.edited_note.setVisible(bool(hidden))
    e.edited_button.setVisible(bool(hidden))

def hidden_edits(e):
    wanted=set(e.edited_ids)
    return [i for i in range(e.table.rowCount()) if wanted and e.table.isRowHidden(i)
            and e.table.item(i,0).data(Qt.UserRole+1) in wanted]

def clear_filters(e):
    e.limit35.setCurrentIndex(0)
    e.find.clear()

def reveal(e):
    """Drop the filters only now, on request, and go to the first edited row."""
    hidden=hidden_edits(e)
    clear_filters(e)
    if hidden:
        t=e.table
        t.blockSignals(True)  # do not move the video
        t.selectRow(hidden[0])
        t.blockSignals(False)
        t.scrollToItem(t.item(hidden[0],3),QAbstractItemView.PositionAtCenter)

def reordered(e):
    v=e.table.verticalHeader()
    return any(v.visualIndex(i)!=i for i in range(e.table.rowCount()))

def sort_view(e,col,again=False,key=None):
    """Sort by a column. A caller's key returns None for rows that belong last either way."""
    if key is None and col not in (None,0,1,2,4):return
    t=e.table
    desc=(e.order35==(col,False)) if not again else bool(e.order35 and e.order35[1])
    e.order35=None if col is None else (col,desc)
    h=t.horizontalHeader()
    h.setSortIndicatorShown(col is not None)
    if col is not None:h.setSortIndicator(col,Qt.DescendingOrder if desc else Qt.AscendingOrder)
    def standard(i):
        if col is None:return i
        item=t.item(i,col)
        if col==4:return item.data(Qt.UserRole)
        if col==0:return int(item.text())
        try:return seconds(item.text())
        except ValueError:return float('inf')
    keys=[(key or standard)(i) for i in range(t.rowCount())]
    indices=sorted((i for i,k in enumerate(keys) if k is not None),key=keys.__getitem__,reverse=desc)
    indices+=[i for i,k in enumerate(keys) if k is None]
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

def spelled(key):
    """Literal text that matches composed and decomposed Vietnamese alike."""
    parts=[]
    for ch in unicodedata.normalize("NFC",key):
        forms={ch,unicodedata.normalize("NFD",ch)}
        base,*marks=unicodedata.normalize("NFD",ch)
        if len(marks)==2:
            for a,b in (marks,marks[::-1]):
                forms|={unicodedata.normalize("NFC",base+a)+b,base+a+b}
        parts.append("(?:"+"|".join(map(re.escape,sorted(forms,key=len,reverse=True)))+")" if len(forms)>1 else re.escape(ch))
    return "".join(parts)+r"(?![\u0300-\u036f])"

def pattern(pairs,case,whole):
    def fold(s):
        s=unicodedata.normalize("NFC",s)
        return s if case else s.casefold()
    mapping={}
    for a,b in pairs.items():
        key=fold(a)
        if key in mapping and mapping[key]!=b:raise ValueError("Quy tắc mâu thuẫn • "+a)
        mapping[key]=b
    body="|".join(map(spelled,sorted(pairs,key=len,reverse=True)))
    if whole:body=r"(?<!\w)(?:"+body+r")(?!\w)"
    rx=re.compile(body,0 if case else re.I)
    return rx,lambda m:mapping.get(fold(m[0]),m[0])

STOPS=tuple(",.;:!?…")

def without(text,spans):
    """Remove spans, and only the space or punctuation each would leave doubled or dangling."""
    for a,b in reversed(spans):
        left,right=text[:a],text[b:]
        if any(c.isalnum() for c in text[a:b]):
            before,after=left.rstrip(),right.lstrip()
            if not before and after[:1] in STOPS:
                right=after.lstrip("".join(STOPS))      # ". ngoài" -> " ngoài"
            elif before[-1:] in STOPS and after[:1] in STOPS:
                if before[-1] in ",;:" and after[0] in ".!?…":left=before[:-1]
                else:right=after.lstrip("".join(STOPS)) # "Dạ. . Vâng" -> "Dạ. Vâng"
        if (not left or left[-1:].isspace()) and right[:1].isspace():right=right[1:]
        elif not right or right[:1] in ",.;:!?…":left=left.rstrip(" ")
        text=left+right
    return text

def spaced(text,spans):
    """Put one space where each span was, without doubling a space already there."""
    for a,b in reversed(spans):
        left,right=text[:a],text[b:]
        joined=left[-1:].strip() and right[:1].strip()
        text=left+" "+right if joined else without(text,[(a,b)])
    return text

class Replace(QDialog):
    """Find only locates. Every write goes through a preview that is still current.

    Rows are tracked by their stable ID, never by position or display number.
    """
    def __init__(self,e):
        super().__init__(e)
        self.e=e
        self.setWindowTitle("Tìm và thay thế")
        self.resize(960,680)
        self.saved=DATA/"Dictionary"/"ocr_replacements.txt"
        self.read_rows()
        ids=[r["id"] for r in self.rows]
        self.selected={ids[i] for i in e.selected()}
        self.visible={n for i,n in enumerate(ids) if not e.table.isRowHidden(i)}
        # What Undo returns to, with the editor's older undo steps kept behind it.
        self.original=self.rows
        self.earlier=e.history+([e.snapshot] if e.snapshot else [])
        self.changed=False
        box=QVBoxLayout(self)
        self.key=QLineEdit(e.find.text())
        self.key.setPlaceholderText(say(e,"Tìm kiếm"))
        self.scope=combo([say(e,s) for s in ("Toàn bộ transcript","Dòng đang hiện","Dòng đã chọn")])
        if self.selected:self.scope.setCurrentIndex(2)
        row(box,label("Tìm"),self.key,self.scope,btn("Tìm tất cả",self.preview,True),
            btn("Tìm trước",self.previous),btn("Tìm tiếp",self.next))
        self.key.returnPressed.connect(self.next)
        self.case=QCheckBox("Phân biệt hoa thường")
        self.whole=QCheckBox("Nguyên từ")
        self.batch=QCheckBox("Dùng danh sách TXT")
        row(box,self.case,self.whole,self.batch)
        self.found=QPlainTextEdit()
        self.found.setReadOnly(True)
        self.found.setMaximumHeight(62)
        self.found.setPlaceholderText(say(e,"Câu chứa kết quả đang chọn"))
        box.addWidget(self.found)
        self.value=QLineEdit()
        self.value.setPlaceholderText(say(e,"Thay bằng (để trống = chỉ bỏ cụm từ đang tìm)"))
        self.single=btn("Thay một",self.one)
        self.all_checked=btn("Thay các dòng đã tích",self.apply,True)
        self.everything=btn("Thay tất cả trong phạm vi",self.apply_all)
        # Only for TXT rules without a right side. A single phrase uses an empty replacement.
        self.erase=btn(say(e,"Xóa cụm từ…"),self.delete_phrase)
        self.erase.setToolTip("Bỏ các cụm từ không có vế phải trong danh sách TXT. Có hỏi lại.")
        self.erase.hide()
        self.batch.toggled.connect(self.erase.setVisible)
        row(box,label("Thay"),self.value,self.single,self.all_checked,self.everything)
        self.listing=QPlainTextEdit()
        self.listing.setPlaceholderText(say(e,"Mỗi dòng một cặp, ví dụ toup 123 = soup cua"))
        self.listing.setMaximumHeight(92)
        box.addWidget(self.listing)
        if self.saved.is_file():self.listing.setPlainText(self.saved.read_text("utf-8-sig"))
        row(box,btn("Nhập TXT",self.load),btn("Thêm cặp",self.append),btn("Lưu từ điển",self.save))
        self.note=label("")
        box.addWidget(self.note)
        self.hidden_note=label("")
        self.show_edited=btn("Hiện dòng vừa sửa",self.reveal)
        row(box,self.hidden_note,self.show_edited)
        self.hidden_note.hide()
        self.show_edited.hide()
        self.t=QTableWidget(0,5)
        self.t.setHorizontalHeaderLabels(["STT","Bắt đầu","Bản gốc","Sau thay thế","Số lần"])
        self.t.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.t.horizontalHeader().setSectionResizeMode(2,QHeaderView.Stretch)
        self.t.horizontalHeader().setSectionResizeMode(3,QHeaderView.Stretch)
        self.t.setSelectionMode(QAbstractItemView.SingleSelection)
        self.t.cellClicked.connect(self.pick)
        box.addWidget(self.t)
        row(box,btn("Hoàn tác",self.undo),self.erase,btn("Đóng",self.reject))
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)
        for signal in [self.key.textChanged,self.listing.textChanged,self.scope.currentIndexChanged,self.case.toggled,self.whole.toggled,self.batch.toggled]:
            signal.connect(self.clear)
        self.value.textChanged.connect(self.update_preview)
        self.clear()

    def read_rows(self):
        self.rows=self.e.rows()
        self.place={r["id"]:i for i,r in enumerate(self.rows)}

    def update_preview(self,*_):
        if self.results and not self.batch.isChecked():
            previous=self.cursor317
            unchecked=self.unchecked()
            self.preview()
            self.restore_checks(unchecked)
            if 0<=previous<len(self.hits):
                self.show_hit(previous)

    def unchecked(self):
        return {rid for n,(rid,_) in enumerate(self.results) if self.t.item(n,0).checkState()!=Qt.Checked}

    def restore_checks(self,unchecked):
        for n,(rid,_) in enumerate(self.results):
            if rid in unchecked:self.t.item(n,0).setCheckState(Qt.Unchecked)

    def clear(self,*_):
        self.t.setRowCount(0)
        self.results=[]   # (row ID, text after replacing every match, None when no words remain)
        self.hits=[]      # (index in results, start, end)
        self.cursor317=-1
        self.current=None
        self.found.clear()
        for b in (self.single,self.all_checked,self.everything,self.erase):b.setEnabled(False)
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

    def query(self):
        """Everything the preview depends on. A write is refused once this differs."""
        return (self.key.text(),self.value.text(),self.listing.toPlainText(),self.scope.currentIndex(),
                self.case.isChecked(),self.whole.isChecked(),self.batch.isChecked())

    def pairs(self):
        pairs=rules(self.listing.toPlainText()) if self.batch.isChecked() else {self.key.text():self.value.text()}
        if any(not a.strip() for a in pairs):raise ValueError("Nhập từ cần tìm.")
        return pairs

    def in_scope(self):
        chosen=(None,self.visible,self.selected)[self.scope.currentIndex()]
        return [r for r in self.rows if chosen is None or r["id"] in chosen]

    def preview(self):
        self.clear()
        try:
            pairs=self.pairs()
            self.blank={a:b for a,b in pairs.items() if not b.strip()}
            self.rx,self.sub=pattern(pairs,self.case.isChecked(),self.whole.isChecked())
        except ValueError as exc:
            self.note.setText(str(exc))
            return
        total=changes=0
        shown=[]
        for r in self.in_scope():
            old=r["text"]
            spans=[m for m in self.rx.finditer(old)]
            if not spans:continue
            new=self.rewritten(old,spans)
            self.hits.extend((len(self.results),m.start(),m.end()) for m in spans)
            total+=len(spans)
            changes+=new!=old
            self.results.append((r["id"],new))
            shown.append((str(self.place[r["id"]]+1),stamp(r["start"]),old,EMPTY if new is None else new if new!=old else "—",str(len(spans))))
        self.t.setRowCount(len(shown))
        for n,cells in enumerate(shown):
            for col,s in enumerate(cells):
                item=QTableWidgetItem(s)
                item.setFlags(item.flags()&~Qt.ItemIsEditable)
                item.setToolTip(s)
                if col==0:item.setCheckState(Qt.Checked)
                self.t.setItem(n,col,item)
        self.current=self.query()
        for b in (self.single,self.all_checked,self.everything):b.setEnabled(bool(changes))
        self.erase.setEnabled(bool(total) and bool(self.blank))
        if not total:
            self.note.setText("Không tìm thấy trong phạm vi đã chọn.")
        elif changes:
            effect="" if self.batch.isChecked() or self.value.text().strip() else (
                " Thay bằng khoảng trắng." if self.value.text() else " Chỉ bỏ cụm từ đang tìm, giữ phần còn lại của câu.")
            gone=sum(new is None for _,new in self.results)
            if gone:effect+=f" {gone} dòng hết chữ sẽ bị xóa."
            self.note.setText(f"{total} vị trí • {len(self.results)} dòng • {changes} dòng sẽ đổi. Bỏ tích để giữ nguyên."+effect)
        else:
            self.note.setText(f"{total} vị trí • {len(self.results)} dòng. Nhập nội dung thay để bật các nút Thay.")

    def rewritten(self,old,spans):
        """The line with these matches replaced, or None if no words would remain."""
        value=self.value.text()
        if self.batch.isChecked() or value.strip():
            for m in reversed(spans):old=old[:m.start()]+self.swap(m)+old[m.end():]
            return old
        return self.remaining(old,(spaced if value else without)(old,[m.span() for m in spans]))

    @staticmethod
    def remaining(old,new):
        """None when the removed text held the last words, so nothing is left to read."""
        spoken=lambda s:any(c.isalnum() for c in s)
        return None if not new.strip() or spoken(old) and not spoken(new) else new.strip()

    def swap(self,m):
        """A TXT rule with nothing after "=" leaves the text alone; only Delete phrase applies it."""
        new=self.sub(m)
        return new if new.strip() else m[0]

    def usable(self):
        """Refresh instead of writing when the query or the table changed after the preview."""
        if self.current==self.query() and self.e.rows()==self.rows:return True
        self.read_rows()
        self.preview()
        if self.results:self.note.setText("Dữ liệu đã đổi nên kết quả được làm mới. Kiểm tra lại rồi thay.")
        return False

    def pick(self,n,col):
        if self.hits:
            self.show_hit(next(k for k,hit in enumerate(self.hits) if hit[0]==n))

    def show_hit(self,k):
        self.cursor317=k
        n,a,b=self.hits[k]
        i=self.place[self.results[n][0]]
        text=self.rows[i]["text"]
        self.t.selectRow(n)
        self.t.scrollToItem(self.t.item(n,2))
        self.found.setPlainText(text)
        # Qt counts UTF-16 units, Python counts characters.
        units=lambda s:len(s.encode("utf-16-le"))//2
        mark=QTextEdit.ExtraSelection()
        mark.cursor=QTextCursor(self.found.document())
        mark.cursor.setPosition(units(text[:a]))
        mark.cursor.setPosition(units(text[:b]),QTextCursor.KeepAnchor)
        mark.format.setBackground(QColor("#ffd54a"))
        mark.format.setForeground(QColor("#1b1b1b"))
        self.found.setExtraSelections([mark])
        if not self.e.table.isRowHidden(i):
            self.e.table.scrollToItem(self.e.table.item(i,3))
        self.note.setText(f"{k+1}/{len(self.hits)}  •  STT {i+1}  •  {a+1}–{b}  •  {text[a:b]}")

    def step(self,by):
        if self.current!=self.query():self.preview()
        if self.hits:
            k=self.cursor317+by if self.cursor317>=0 else (0 if by>0 else -1)
            self.show_hit(k%len(self.hits))

    def next(self):self.step(1)

    def previous(self):self.step(-1)

    def one(self):
        if self.cursor317<0 or not self.usable():
            self.next()  # show which match is meant before changing anything
            return
        n,a,b=self.hits[self.cursor317]
        rid=self.results[n][0]
        place=self.place[rid]
        old=self.rows[place]["text"]
        match=self.rx.match(old,a)
        if not match or match.end()!=b:return
        new=self.rewritten(old,[match])
        if new==old or not self.agreed({rid:new}):return
        unchecked=self.unchecked()
        if not self.commit({rid:new}):return
        self.preview()
        self.restore_checks(unchecked)
        # Resume beyond the inserted text, including when the replacement contains the key.
        here=(place,0 if new is None else len(new)-len(old)+b)
        for k,(row_,start,_) in enumerate(self.hits):
            if (self.place[self.results[row_][0]],start)>=here:
                self.show_hit(k)
                break
        else:
            self.single.setEnabled(False)
            self.note.setText("Đã đến cuối. Nhấn Tìm tiếp để bắt đầu lại.")

    def apply(self):
        if not self.results:self.preview();return
        if not self.usable():return
        ticked={rid:new for n,(rid,new) in enumerate(self.results) if self.t.item(n,0).checkState()==Qt.Checked}
        if self.agreed(ticked):self.commit(ticked)

    def agreed(self,changes):
        """Only the loss of whole lines is confirmed. Other edits are previewed and can be undone."""
        n=sum(new is None for new in changes.values())
        if n and n==len(self.rows):
            self.note.setText("Mọi dòng sẽ hết chữ nên chưa thay gì. Bỏ tích dòng cần giữ.")
            return False
        return not n or self.e.m.ask(f"{n} dòng không còn chữ sau khi thay sẽ bị xóa. Tiếp tục?")

    def apply_all(self):
        if not self.results or not self.usable():return
        skipped=len(self.unchecked())
        if skipped and not self.e.m.ask(f"{skipped} dòng đang bỏ tích. Thay cả những dòng đó?"):return
        if self.agreed(dict(self.results)):self.commit(dict(self.results))

    def delete_phrase(self):
        """Apply the TXT rules that have nothing after "="."""
        if not self.results or not self.usable():return
        ticked={rid for rid,_ in self.results}-self.unchecked()
        changes={}
        for n,(rid,_) in enumerate(self.results):
            old=self.rows[self.place[rid]]["text"]
            spans=[(m.start(),m.end()) for m in self.rx.finditer(old) if not self.sub(m).strip()]
            if rid not in ticked or not spans:continue
            new=changes[rid]=self.remaining(old,without(old,spans))
            self.t.item(n,3).setText(EMPTY if new is None else new)
        if not changes:
            self.note.setText("Không có dòng nào để xóa cụm từ.")
            return
        if not self.e.m.ask(f"Bỏ cụm từ khỏi {len(changes)} dòng đã tích? Xem cột Sau thay thế.") or not self.agreed(changes):
            self.preview()
            return
        self.commit(changes)

    def commit(self,changes):
        texts={r["id"]:r["text"] for r in self.rows}
        if any(t is not None and not t.strip() for t in changes.values()):
            self.note.setText("Lời thoại sẽ trống. Bỏ tích dòng đó hoặc dùng Xóa.")
            return
        changes={rid:v for rid,v in changes.items() if v!=texts[rid]}
        if not changes:return
        edited=[dict(r,text=changes[r["id"]],status="ocr") if r["id"] in changes else r
                for r in self.rows if changes.get(r["id"],"") is not None]
        return self.write(edited,True,changes)
    def write(self,edited,changed,ids=()):
        if changed:
            done=self.e.save_rows3110(edited,self.original,self.earlier,ids)
        else:
            done=self.e.save_rows3110(edited,self.earlier[-1] if self.earlier else None,self.earlier[:-1])
        if not done:
            self.note.setText(self.e.m.status.text()+" • Bảng được giữ như trước, có thể thử lại.")
            return
        gone=len(set(ids)-{r["id"] for r in edited})
        self.read_rows()
        self.changed=changed
        self.clear()
        self.note.setText(f"Đã lưu thay đổi ở {len(ids)} dòng."+(f" Đã xóa {gone} dòng hết chữ." if gone else "") if changed else "Đã hoàn tác.")
        self.mark_hidden()
        return True
    def mark_hidden(self):
        n=len(hidden_edits(self.e))
        self.hidden_note.setText(f"Đã sửa, {n} dòng đang bị ẩn bởi bộ lọc" if n else "")
        self.hidden_note.setVisible(bool(n))
        self.show_edited.setVisible(bool(n))
    def reveal(self):
        reveal(self.e)
        self.mark_hidden()
    def undo(self):
        if self.changed:self.write(self.original,False)
