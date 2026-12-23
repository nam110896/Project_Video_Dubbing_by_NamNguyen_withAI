from .widgets import *
from PySide6.QtWidgets import QDialog
from core import transcript310 as tr
from core.subtitle_manager import stamp

def preview(editor,rows,name,kind,overlap=0,apply=True):
    m=editor.m
    video=Path(m.require()['path']).name
    d=QDialog(editor)
    d.setWindowTitle('Transcript • '+name)
    d.resize(850,470)
    box=QVBoxLayout(d)
    for text in (video,name,kind+'  •  '+tr.issue(video,name,rows),
                 f"{len(rows)} rows   •   {stamp(max(x['end'] for x in rows))} / {stamp(m.video['duration'])}   •   Overlap {overlap}"):
        w=label(text);w.setTextFormat(Qt.PlainText);box.addWidget(w)
    t=QPlainTextEdit()
    t.setReadOnly(True)
    t.setPlainText('\n'.join(f"{stamp(x['start'])} → {stamp(x['end'])}   [{x.get('speaker','A')}]   {x['text']}" for x in rows))
    box.addWidget(t)
    if kind=='Timeline':
        box.addWidget(btn('Đóng',d.reject))
    else:
        row(box,btn('Chọn lại file',lambda:d.done(2)),btn('Hủy',d.reject),btn('Vẫn sử dụng' if '⚠' in tr.issue(video,name,rows) else 'Áp dụng',d.accept,True))
    ans=d.exec();d.deleteLater()
    return ans

def choose_range(editor,problem,name,duration):
    from core.subtitle_manager import seconds
    m=editor.m
    en=getattr(getattr(m,'appearance',None),'en',False)
    def t(vi,english):return english if en else vi
    d=QDialog(editor)
    d.setWindowTitle(t("Transcript dài hơn video","Transcript exceeds video duration"))
    d.resize(740,370)
    box=QVBoxLayout(d)
    r=problem.rows[problem.index]
    box.addWidget(label(f"Video • {Path(m.video['path']).name}  |  {stamp(duration)}"))
    box.addWidget(label(f"Transcript • {name}  |  {stamp(problem.end)}"))
    box.addWidget(label(t("Dòng đầu tiên vượt video","First row outside video")+
        f" • {problem.index+1}   {stamp(r['start'])} → {stamp(r['end'])}\n{r['text'][:200]}"))
    box.addWidget(label(t("Nếu đây là video cắt, nhập mốc trên bản gốc ứng với giây 0 của video. Nếu khác phim, hãy chọn lại tệp.",
        "For a clip, enter the source time at video zero. For a different film, choose another file.")))
    field=QLineEdit("00:00:00,000")
    row(box,label(t("Bắt đầu trong transcript","Start in transcript")),field)
    summary=label("")
    box.addWidget(summary)
    use=btn(t("Xem trước đoạn khớp","Preview matching range"),d.accept,True)
    cancel=btn(t("Hủy","Cancel"),d.reject)
    row(box,btn(t("Chọn lại file","Choose another file"),lambda:d.done(2)),cancel,use)
    cancel.setDefault(True)
    result=[]
    def update(*_):
        result.clear()
        use.setEnabled(False)
        try:
            offset=seconds(field.text())
            part,trimmed=tr.window(problem.rows,duration,offset)
        except (ValueError,OverflowError):
            summary.setText("HH:MM:SS,mmm")
            return
        n=len(part)
        summary.setText(f"{stamp(offset)} → {stamp(offset+duration)}\n"+
            t(f"Giữ {n}/{len(problem.rows)} dòng • Rút mốc {trimmed} dòng • Giữ nguyên tệp gốc",
              f"Keep {n}/{len(problem.rows)} rows • Trim {trimmed} boundaries • Preserve source file"))
        if part:
            result.extend([part,offset])
            use.setEnabled(True)
    field.textChanged.connect(update)
    update()
    ans=d.exec()
    d.deleteLater()
    return ans,result


# mode, extension, name, Vietnamese hint, English hint
FORMATS = (
    ('srt','srt','SRT','Phụ đề có mốc, có thể kèm [Vai A]','Timed captions with optional [Vai A]'),
    ('txt','txt','TXT • VietDub','Mã số, mốc và lời thoại trên các dòng riêng','Number, time and dialogue on separate lines'),
    ('vtt','vtt','WebVTT • Google Drive','Tệp .vtt đã tải về','Downloaded .vtt file'),
    ('youtube','txt','YouTube','Mốc 0:12 và lời thoại','Timestamp 0:12 and dialogue'),
    ('inline','txt','TXT • Timeline','Mỗi dòng một mốc bắt đầu --> kết thúc | lời thoại','One start --> end | dialogue per line'),
    ('plain','txt','TXT','Một câu mỗi dòng theo thứ tự, không ID','One sentence per row in order, no IDs'),
    ('vietcheck','txt','VietCheck','Kết quả AI theo ID, BO hoặc V6','AI results with IDs, BO or V6'),
)


def choose(editor,paste,old):
    en = getattr(getattr(editor.m,'appearance',None),'en',False)
    d = QDialog(editor)
    d.setWindowTitle(('Paste transcript' if paste else 'Import transcript') if en else
                     ('Dán transcript' if paste else 'Nhập Transcript'))
    d.setMinimumWidth(520)
    box = QVBoxLayout(d)
    box.addWidget(label(Path(editor.m.video['path']).name))
    for i,(key,ext,title,vi,eng) in enumerate(FORMATS):
        if key=='srt':
            box.addWidget(label('Replace table after preview' if en else 'Thay toàn bộ bảng sau khi xem trước'))
        if key==('inline' if old else 'plain'):
            box.addWidget(label('Edit existing rows • Keep timing' if en else 'Cập nhật bảng hiện có • Giữ mốc và vai'))
        button=btn(title+'   ·   '+(eng if en else vi),lambda code=i+1:d.done(code))
        button.setObjectName('import_'+key)
        if key in ('plain','vietcheck') and not old:
            button.setEnabled(False)
            button.setToolTip('Requires existing rows' if en else 'Cần bảng thoại hiện có')
        box.addWidget(button)
    box.addWidget(btn('Cancel' if en else 'Hủy',d.reject))
    answer=d.exec()
    d.deleteLater()
    return FORMATS[answer-1] if answer else None


def load(editor,paste=False,path=''):
    m=editor.m
    duration=m.require()['duration']
    old=editor.rows()
    en=getattr(getattr(m,'appearance',None),'en',False)
    draft=''
    while True:
        spec=choose(editor,paste,old)
        if not spec:return False
        mode,ext,title,vi,eng=spec
        if paste:
            dialog=QDialog(editor)
            dialog.setWindowTitle(title)
            dialog.resize(760,480)
            layout=QVBoxLayout(dialog)
            layout.addWidget(label(eng if en else vi))
            field=QPlainTextEdit()
            field.setPlaceholderText("Ctrl + V")
            field.setPlainText(draft)
            layout.addWidget(field)
            row(layout,btn("Paste" if en else "Dán transcript",field.paste),
                btn("Cancel" if en else "Hủy",dialog.reject),
                btn("Preview" if en else "Xem trước",dialog.accept,True))
            ok=dialog.exec()
            draft=text=field.toPlainText()
            dialog.deleteLater()
            if not ok:return False
            name='Clipboard.'+ext
        else:
            path=path or QFileDialog.getOpenFileName(editor,title,'',f'{title} (*.{ext})')[0]
            if not path:return False
            name=Path(path).name
        try:
            if not paste:
                raw=Path(path).read_bytes()
                text=raw.decode('utf16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig')
            result=prepare(editor,old,duration,mode,text,name)
        except (ValueError,OSError) as exc:
            QMessageBox.warning(editor,title,name+'\n'+str(exc))
            result=2
        if result==2:
            path=''
            continue
        if not result:return False
        return apply_import(editor,old,name,text,*result)


def prepare(editor,old,duration,mode,text,name):
    offset=0
    groups=None
    if text.lstrip().startswith(('MÃ YÊU CẦU','YÊU CẦU VIETCHECK V6')):
        raise ValueError('Cần kết quả VietCheck.')
    if mode=='vietcheck':
        from .chat_txt import parse
        tr.validate(old,duration)
        groups=parse(old,text)
        rows=[r for _,r in groups if r]
        kind,overlap='VietCheck',0
    else:
        try:
            rows,kind,overlap=tr.parse(text,duration,original=old,mode=mode)
        except tr.OutsideVideo as problem:
            answer,result=choose_range(editor,problem,name,duration)
            if answer==2:return 2
            if answer!=1 or not result:return False
            rows,offset=result
            kind,overlap=problem.kind,problem.overlap
    if not rows:raise ValueError("Chưa có transcript.")
    answer=preview(editor,rows,name,kind,overlap)
    if answer!=1:return answer
    return rows,kind,offset,groups


def apply_import(editor,old,name,text,rows,kind,offset,groups):
    m=editor.m
    tr.archive(m,old,'before_import')
    if kind=='VietCheck':
        if not editor.suggest(old,groups,'VietCheck TXT • '+name):return False
    else:
        m.show_rows(rows)
        if old:
            editor.snapshot=old
            editor.undo_button.setEnabled(True)
            if kind=='VietDub':
                from core.cleaning302 import learned
                try:learned(old,rows,m.workspace.home.name)
                except (ValueError,OSError) as e:m.status.setText(str(e))
    editor.last310={}
    tr.record(m,editor.rows(),name,kind,text,offset)
    if not m.workspace.flush(True):raise ValueError(m.status.text())
    return True

def source(editor):
    m=editor.m
    m.require()
    p=tr.directory(m)/'original.txt'
    if not p.is_file():raise ValueError('Chưa có transcript gốc.')
    rows=tr.read_txt(p)
    tr.validate(rows,m.video['duration'])
    ans=preview(editor,rows,p.name,'Original')
    if ans==2:return load(editor)
    if ans==1:
        old=editor.rows()
        tr.archive(m,old,'before_restore')
        m.show_rows(rows)
        editor.snapshot=old
        editor.undo_button.setEnabled(bool(old))
        m.workspace.flush(True)

def compare(editor):
    """Only display the archived pair for the current import."""
    import json
    m=editor.m
    m.require()
    root=tr.directory(m)
    path=root/"translation.json"
    if not path.is_file():return m.info("Chưa có bản dịch.")
    state=json.loads(path.read_text("utf8"))
    before,after=state["rows"],state["translated"]
    d=QDialog(editor)
    d.setWindowTitle("Original ↔ "+state["target"])
    d.resize(940,550)
    box=QVBoxLayout(d)
    table=QTableWidget(len(before),3)
    table.setHorizontalHeaderLabels(["Timeline","Original",state["target"]])
    for i,(x,y) in enumerate(zip(before,after,strict=True)):
        for j,text in enumerate([stamp(x["start"]),x["text"],y["text"]]):
            item=QTableWidgetItem(text)
            item.setFlags(item.flags() & ~Qt.ItemIsEditable)
            table.setItem(i,j,item)
    for i in [1,2]:table.horizontalHeader().setSectionResizeMode(i,QHeaderView.Stretch)
    table.resizeRowsToContents()
    box.addWidget(table)
    row(box,btn("Đóng",d.reject),btn("Bản gốc",lambda:d.done(2)),btn("Bản dịch",d.accept))
    ans=d.exec()
    d.deleteLater()
    if ans not in (1,2):return
    old=editor.rows()
    chosen=after if ans==1 else before
    tr.validate(chosen,m.video["duration"])
    if tr.identity(old)==tr.identity(chosen):return
    if not m.ask("Thay bảng hiện tại? Bản cũ được lưu trong History."):return
    tr.archive(m,old,"before_compare")
    editor.fill(chosen)
    editor.snapshot=old
    editor.undo_button.setEnabled(bool(old))
    if not m.workspace.flush(True):raise ValueError(m.status.text())
