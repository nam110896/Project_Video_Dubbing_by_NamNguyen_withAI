"""Review and update the offline cleaning dictionary without installing Python packages."""
import json
from .widgets import *
from PySide6.QtWidgets import QDialog
from core import cleaning302 as engine
from core.subtitle_manager import read_srt, read_txt, atomic

MODE_LABELS = (
    ("safe", "An toàn • Chuẩn hóa, đề xuất"),
    ("balanced", "Cân bằng • Sửa lỗi đã kiểm định"),
    ("deep", "Chuyên sâu • AI kiểm tra thêm"),
)


def mode_box():
    w=combo([])
    for key,name in MODE_LABELS:w.addItem(name,key)
    w.setCurrentIndex(1)
    return w


def pick_file(parent,title,types):
    return QFileDialog.getOpenFileName(parent,title,"",types)[0]


def transcript(path):
    return engine.read_learning_transcript(path)


class Dictionary(QDialog):
    def __init__(self,parent):
        super().__init__(parent)
        self.setWindowTitle("Dữ liệu Thanh lọc • 3.0.2")
        self.resize(1080,650)
        box=QVBoxLayout(self)
        self.note=label("")
        box.addWidget(self.note)
        row(box,btn("Nhập Excel",self.load),btn("Nhập TXT",self.load_txt),btn("Học từ transcript",self.learn),btn("Lưu tên bảo vệ",self.save_protected),btn("Khôi phục bản trước",self.restore))
        self.search=QLineEdit()
        self.search.setPlaceholderText("Tìm ID, từ, cụm từ hoặc điều kiện")
        self.scope=combo(["Tất cả quy tắc","Chờ duyệt","Đã học","Ưu tiên chạy thử"])
        row(box,self.search,self.scope)
        self.table=QTableWidget(0,6)
        self.table.setHorizontalHeaderLabels(["ID","Chính sách","Mẫu lỗi","Đề xuất","Bằng chứng","Điều kiện / Cảnh báo"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        for i in (2,3,5):self.table.horizontalHeader().setSectionResizeMode(i,QHeaderView.Stretch)
        box.addWidget(self.table)
        self.protected=QPlainTextEdit()
        self.protected.setPlaceholderText("Từ / tên cần giữ nguyên • một mục mỗi dòng")
        self.protected.setMaximumHeight(82)
        box.addWidget(label("Từ và tên riêng bảo vệ toàn app"))
        box.addWidget(self.protected)
        row(box,btn("Duyệt làm gợi ý",lambda:self.approve(False)),btn("Duyệt tự động",lambda:self.approve(True)),btn("Xuất dữ liệu JSON",self.export),btn("Đóng",self.accept,True))
        self.search.textChanged.connect(self.refresh)
        self.scope.currentIndexChanged.connect(self.refresh)
        self.reload()

    def reload(self):
        self.pack=engine.enriched(engine.read_pack())
        self.protected.setPlainText("\n".join(self.pack.get("protected",[])))
        self.refresh()

    def refresh(self,*_):
        if not hasattr(self,"pack"):return
        p=self.pack;t=self.table
        records=p["rules"]+p.get("custom",[])+p.get("pending",[])
        n=self.scope.currentIndex()
        if n==1:records=p.get("pending",[])
        elif n==2:records=p.get("custom",[])
        elif n==3:records=[r for r in p["rules"] if r.get("priority")=="Ưu tiên chạy thử"]
        term=self.search.text().casefold()
        records=[r for r in records if not term or term in json.dumps(r,ensure_ascii=False).casefold()]
        self.active=records
        t.setRowCount(len(records))
        trusted={r["id"]:r for r in engine.bundled()["rules"] if r["id"] in engine.TRUSTED}
        for i,r in enumerate(records):
            status="Chờ duyệt" if r in p.get("pending",[]) else "Tự động" if engine.safe_rule(r,trusted) else r["action"]
            values=[r["id"],status,r.get("old") or r.get("pattern",""),r.get("new",""),f'{r.get("matched",r.get("count",0))}/{r.get("candidates",r.get("count",0))} • {r.get("episodes",len(r.get("sources",[])))} dự án',r.get("condition","")+" "+r.get("warning","")]
            for k,v in enumerate(values):
                item=QTableWidgetItem(str(v));item.setToolTip(str(v));t.setItem(i,k,item)
        self.note.setText(f'{p["source"]} • {len(p["rules"])} quy tắc • {len(p.get("pending",[]))} chờ duyệt • {len(p.get("custom",[]))} đã học • {len(records)} kết quả')

    def act(self,fn):
        try:
            result=fn()
            self.reload()
            if result is not None:self.note.setText(str(result)+" • "+self.note.text())
        except Exception as exc:
            self.note.setText("Lỗi • "+str(exc))

    def load(self):
        p=pick_file(self,"Nhập danh sách lỗi","Excel (*.xlsx)")
        if p and QMessageBox.question(self,"Cập nhật","Thay bộ quy tắc Excel dùng chung? Giữ quy tắc đã học và tạo bản sao trước khi lưu.")==QMessageBox.Yes:
            self.act(lambda:len(engine.import_pack(p)["rules"]))

    def load_txt(self):
        p=pick_file(self,"Nhập lỗi OCR","TXT (*.txt)")
        if not p:return
        def action():
            from .editor35 import rules
            pairs=rules(Path(p).read_text("utf-8-sig"))
            pack=engine.read_pack()
            known={r["id"] for r in pack.get("pending",[])+pack.get("custom",[])}
            added=0
            for a,b in pairs.items():
                if not a or not b or len(a)>160 or len(b)>200:continue
                rid="U-"+engine.digest((a.casefold(),b.casefold()))[:12]
                if rid not in known:
                    pack.setdefault("pending",[]).append(dict(id=rid,old=a,new=b,action="REVIEW",sources=[],count=0))
                    added+=1
            engine.save_pack(pack)
            return f"{added} cặp chờ duyệt"
        self.act(action)

    def learn(self):
        a=pick_file(self,"Transcript gốc","Transcript (*.txt *.srt)")
        if not a:return
        b=pick_file(self,"Transcript đã kiểm duyệt","Transcript (*.txt *.srt)")
        if b:self.act(lambda:f"{engine.learned(transcript(a),transcript(b),engine.digest(transcript(a))[:20])} ứng viên mới")

    def save_protected(self):
        def action():
            p=engine.read_pack()
            p["protected"]=sorted(set(s.strip() for s in self.protected.toPlainText().splitlines() if s.strip()))
            engine.save_pack(p)
            return "Đã lưu danh sách"
        self.act(action)

    def restore(self):
        if QMessageBox.question(self,"Khôi phục","Dùng bản từ điển trước? Bản hiện tại vẫn có bản sao.")==QMessageBox.Yes:
            self.act(lambda:engine.restore_pack() and "Đã khôi phục")

    def approve(self,auto):
        selected=[self.active[i.row()]["id"] for i in self.table.selectionModel().selectedRows()]
        if not selected:self.note.setText("Chọn quy tắc ở danh sách Chờ duyệt.");return
        if auto and QMessageBox.question(self,"Duyệt tự động","Bạn xác nhận cách sửa đúng trong các ngữ cảnh khác? Chỉ bật nếu đủ bằng chứng và không có xung đột.")!=QMessageBox.Yes:return
        def action():
            ok=0;errors=[]
            for rid in selected:
                try:engine.approve_candidate(rid,automatic=auto);ok+=1
                except ValueError as exc:errors.append(f"{rid}: {exc}")
            return f"Đã duyệt {ok}/{len(selected)} • "+" | ".join(errors[:4])
        self.act(action)

    def export(self):
        p=QFileDialog.getSaveFileName(self,"Xuất kho dữ liệu","cleaning_rules.json","JSON (*.json)")[0]
        if p:self.act(lambda:atomic(p,json.dumps(self.pack,ensure_ascii=False,indent=2)) or "Đã xuất")


def open_dictionary(parent):
    d=Dictionary(parent);d.exec();d.deleteLater()


def preview(editor):
    m=editor.m
    rows=editor.rows()
    if not rows:raise ValueError("Chưa có transcript.")
    d=QDialog(editor);d.setWindowTitle("Thanh lọc V2")
    box=QVBoxLayout(d)
    mode=mode_box()
    mode.setCurrentIndex(m.options.cleaning302.currentIndex())
    box.addWidget(mode)
    box.addWidget(label("Cân bằng và Chuyên sâu chọn sẵn các sửa đổi, xóa nhiễu và gộp trùng ở mốc đầu. Bỏ chọn để giữ dòng gốc. An toàn chỉ chuẩn hóa và gợi ý."))
    merge=QCheckBox("Phát hiện câu trùng • 70% • trong 5 giây");merge.setChecked(True);box.addWidget(merge)
    noise=QCheckBox("Lọc liên kết, số rời và ký tự nhiễu");noise.setChecked(True);box.addWidget(noise)
    row(box,btn("Cập nhật dữ liệu",lambda:open_dictionary(d)),btn("Hủy",d.reject),btn("Xem trước thanh lọc",d.accept,True))
    if not d.exec():d.deleteLater();return
    m.options.cleaning302.setCurrentIndex(mode.currentIndex())
    cfg=engine.snapshot314(mode.currentData(),editor.names)
    cfg["noise314"]=noise.isChecked()
    selected_merge=merge.isChecked()
    d.deleteLater()
    model=m.deep_model.currentText().strip().removeprefix("Ollama/")
    execute_preview(editor,cfg,selected_merge,model)


def execute_preview(editor,cfg,selected_merge,model):
    m=editor.m
    rows=editor.rows()
    if cfg["mode"]=="deep" and getattr(m,"dashboard_busy",lambda:False)():
        if not m.ask("FIFO đang dùng AI. Xem trước bằng chế độ Cân bằng? Dự án vẫn giữ Chuyên sâu khi chạy trong Queue."):
            return
        cfg=dict(cfg,mode="balanced")
    from .review33 import Details
    def done(decisions):
        dialog=Details(editor,rows,[(x["group"],x["best"]) for x in decisions],cleaning=decisions,cleaning_cfg=cfg)
        dialog.exec();dialog.deleteLater()
    names=editor.names
    def action(job):
        decisions=engine.analyze(rows,cfg,merge=selected_merge,noise=cfg.get("noise314",True),job=job)
        if cfg["mode"]=="deep":
            from core import local_review as ai,builtin_qwen as q,ai_inventory as inv
            from core.context_review import parse_names
            from .auto27 import require_model
            kept=engine.result(decisions)
            job.focus_ids=engine.focus(decisions)
            if job.focus_ids:
                require_model(model,job,ai,q,inv)
                reviewed=engine.guard_ai(kept,ai.review(kept,parse_names(names),model,job),cfg)
                for decision,(_,after) in zip((x for x in decisions if x["best"] is not None),reviewed):
                    if after["text"]!=decision["best"]["text"]:
                        decision["flags"].append("AI • Kiểm tra đề xuất")
                        decision["suggestion"]+=" | AI: "+after["text"]
                        decision["proposed"]=after["text"]
        return decisions
    m.run(action,done,stage="clean302",args=dict(cfg=cfg,selected_merge=selected_merge,model=model),no_retry=cfg["mode"]!="deep",preparation=cfg["mode"] in ("safe","balanced"))
