"""Edit a staged copy. Hidden OCR rows stay in their original positions."""
from PySide6.QtWidgets import QDialog
from .widgets import *
from core.subtitle_manager import stamp, validate, cue
from core.subtitle_processor import clean


class Details(QDialog):
    def __init__(self, editor, rows, groups=None, cleaning=None, cleaning_cfg=None):
        super().__init__(editor)
        self.editor = editor
        self.original = rows
        self.positions317 = {id(r): i for i, r in enumerate(rows, 1)}
        self.yellow = groups is None
        self.cleaning=cleaning
        self.cleaning_cfg=cleaning_cfg
        self.proposed={id(d["group"][0]):d.get("proposed") for d in cleaning or []}
        from core.cleaning302 import doubtful
        self.doubt3110={id(d["group"][0]) for d in cleaning or [] if doubtful(d)}
        self.scores={id(d["group"][0]):d["score3110"] for d in cleaning or [] if "score3110" in d}
        self.reasons={id(d["group"][0]):self.reason(d) for d in cleaning or []}
        self.setWindowTitle("Rà Soát OCR" if self.yellow else "Xem trước thanh lọc")
        self.resize(1070, 620)
        threshold = editor.m.ocr.conf.value()
        self.entries = []
        for group, best in (groups if groups is not None else [([r],r) for r in rows]):
            r = group[0]
            visible = not self.yellow or (r["confidence"] < threshold and r["status"]!="approved")
            changed = best is None or len(group)>1 or best!=r
            self.entries.append((group,best,visible,changed))
        if not self.yellow:
            self.entries.sort(key=lambda e:e[0][0]["start"])
        box = QVBoxLayout(self)
        self.note = label("")
        box.addWidget(self.note)
        box.addWidget(label("Ctrl / Shift để chọn nhiều dòng. Nhấp đúp vào lời thoại để sửa. Bỏ dấu chọn ở cột Áp dụng để giữ bản gốc."))
        t = self.table = QTableWidget(0,8 if cleaning is not None else 7)
        t.setHorizontalHeaderLabels(["Áp dụng","STT","Bắt đầu","Vai","OCR","Bản gốc","Lời thoại sau sửa"])
        if cleaning is not None:t.setHorizontalHeaderItem(7,QTableWidgetItem("Điểm giống / Thời gian / Lý do"))
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setSelectionMode(QAbstractItemView.ExtendedSelection)
        t.verticalHeader().hide()
        for i,w in enumerate((108,70,120,45,63)):
            t.setColumnWidth(i,w)
        for i in (5,6):
            t.horizontalHeader().setSectionResizeMode(i,QHeaderView.Stretch)
        self.order35=None
        t.horizontalHeader().setSectionsClickable(True)
        t.horizontalHeader().sectionClicked.connect(self.sort)
        for c,tip in ((0,"Nhấp để đưa dòng cần duyệt lên đầu"),(1,"Nhấp để về thứ tự thời gian"),
                      (2,"Nhấp để về thứ tự thời gian"),(3,"Nhấp để sắp xếp"),(4,"Nhấp để sắp xếp"),
                      (7,"Nhấp để sắp xếp theo điểm giống")):
            if c<t.columnCount():t.horizontalHeaderItem(c).setToolTip(tip)
        box.addWidget(t)
        if cleaning is not None:
            t.horizontalHeader().setSectionResizeMode(7,QHeaderView.Stretch)
            self.flagged314={id(d["group"][0]) for d in cleaning if d["flags"]}
            self.review315={id(d["group"][0]) for d in cleaning if d.get("review315")}
            self.pairs317={id(d["group"][0]) for d in cleaning if any(f.startswith("OCR-70") for f in d["flags"])}
            self.filter302=combo(["Tất cả","Có đề xuất","Cần duyệt","Chỉ dòng gộp","Chỉ dòng xóa","Nhiễu và cụm đa nghĩa","Cặp giống ≥70% cần duyệt"])
            self.filter302.currentIndexChanged.connect(self.filter_rows)
            row(box,self.filter302,btn("Dùng gợi ý đã chọn",self.use_suggestion),btn("Giữ câu sau ở mốc đầu",lambda:self.change("duplicate")))
        row(box,btn("Gộp đã chọn",lambda:self.change("merge")),
            btn("Xóa đã chọn",lambda:self.change("delete")),
            btn("Duyệt chọn",lambda:self.change("approve")),
            btn("Tích / bỏ tích",self.flip),
            btn("Đặt lại",self.reset),btn("Hủy",self.reject),
            btn("Lưu và áp dụng",self.finish,True))
        self.reset()

    @staticmethod
    def reason(d):
        """Similarity, resulting time span, then every rule and review mark."""
        parts=[f'Giống {int(d["score3110"]*100+1e-9)}%'] if "score3110" in d else []
        if d["best"]:parts.append(stamp(d["best"]["start"])+" → "+stamp(d["best"]["end"]))
        return " | ".join(parts+d["codes"]+d["flags"]+([d["suggestion"]] if d["suggestion"] else []))

    def pending(self,entry):
        """Still marked for a decision and not yet approved or removed by the person."""
        group,best,_,_=entry
        return bool(best) and best["status"]!="approved" and id(group[0]) in self.doubt3110

    def rank(self,n):
        """Order of the Áp dụng column: undecided first, then the kind of change."""
        entry=group,best,_,changed=self.work[self.indices[n]]
        if self.pending(entry):return 0
        if not changed:return 5
        return 1 if not best else 2 if len(group)>1 else 4 if best["status"]=="approved" else 3

    def sort(self,col,again=False):
        from .editor35 import sort_view
        t=self.table
        first=lambda n:self.work[self.indices[n]][0][0]
        key={0:self.rank,
             1:lambda n:self.positions317.get(id(first(n)),self.indices[n]+1),
             2:lambda n:first(n)["start"],
             3:lambda n:first(n)["speaker"],
             4:lambda n:first(n)["confidence"],
             7:lambda n:self.scores.get(id(first(n)))}.get(col)
        if not key:return
        sort_view(self,col,again,key)
        # Keep the chosen row in view, so sorting by time shows what is said around it.
        chosen=self.table.selectionModel().selectedRows()
        if chosen and not again:t.scrollTo(chosen[0],QAbstractItemView.PositionAtCenter)

    def flip(self):
        """Tick or untick every selected proposal at once."""
        cells=[self.table.item(x.row(),0) for x in self.table.selectionModel().selectedRows()
               if self.work[self.indices[x.row()]][3]]
        if not cells:
            self.note.setText("Chọn các dòng có đề xuất trước.")
            return
        state=Qt.Unchecked if all(c.checkState()==Qt.Checked for c in cells) else Qt.Checked
        for c in cells:c.setCheckState(state)

    def reset(self):
        self.work = self.entries.copy()
        self.render()

    def render(self):
        t = self.table
        t.setUpdatesEnabled(False)
        t.setRowCount(0)
        self.indices = []
        for i,(group,best,visible,changed) in enumerate(self.work):
            if not visible:
                continue
            n = t.rowCount()
            self.indices.append(i)
            t.insertRow(n)
            r = group[0]
            action = ("Xóa" if not best else "Gộp" if len(group)>1 else
                      "Đã duyệt" if best["status"]=="approved" else "Sửa") if changed else "Giữ"
            pending = self.pending(self.work[i])
            if pending:
                action = action+" • cần duyệt" if changed else "Cần duyệt"
            for k,v in enumerate((action,", ".join(str(self.positions317.get(id(x), i+1)) for x in group),
                                  stamp(r["start"]),r["speaker"],f'{r["confidence"]:.0%}',
                                  " / ".join(x["text"] for x in group),best["text"] if best else "")):
                item = QTableWidgetItem(v)
                if k==4:item.setData(Qt.UserRole,r["confidence"])
                item.setToolTip(v)
                if k!=6 or best is None:
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                if k==0 and pending:
                    font=item.font()
                    font.setBold(True)
                    item.setFont(font)
                if k==0 and changed:
                    item.setCheckState(Qt.Checked)
                t.setItem(n,k,item)
            if self.cleaning is not None:
                reason=self.reasons.get(id(r),"")
                item=QTableWidgetItem(reason);item.setFlags(item.flags()&~Qt.ItemIsEditable);item.setToolTip(reason)
                t.setItem(n,7,item)
        t.setUpdatesEnabled(True)
        if hasattr(self,"filter302"):self.filter_rows()
        if self.order35:
            self.sort(self.order35[0],True)
        changes = sum(changed for _,_,visible,changed in self.work if visible)
        waiting = sum(self.pending(e) for e in self.work if e[2])
        self.note.setText(f"{t.rowCount()} mục hiển thị • {len(self.original)} dòng ban đầu • {changes} thay đổi"+(f" • {waiting} cần duyệt (nhấp tiêu đề Áp dụng để đưa lên đầu)" if waiting else "") if t.rowCount() else "Không còn dòng vàng cần duyệt.")

    def use_suggestion(self):
        for n in {x.row() for x in self.table.selectionModel().selectedRows()}:
            i=self.indices[n]
            g,b,v,c=self.work[i]
            text=self.proposed.get(id(g[0]))
            if b and text and text!=b["text"]:
                self.work[i]=(g,dict(b,text=text),v,True)
                self.table.item(n,6).setText(text)
                self.table.item(n,0).setText("Sửa")
                self.table.item(n,0).setCheckState(Qt.Checked)
        self.note.setText("Kiểm tra nội dung mới rồi Lưu và áp dụng.")

    def filter_rows(self,*_):
        if not hasattr(self,"filter302"):return
        for n,i in enumerate(self.indices):
            g,b,v,changed=self.work[i]
            mode=self.filter302.currentIndex()
            show=(True,changed,id(g[0]) in self.flagged314,
                  changed and b is not None and len(g)>1,changed and b is None,id(g[0]) in self.review315,
                  id(g[0]) in getattr(self,"pairs317",()))
            self.table.setRowHidden(n,not show[mode])

    def collect(self):
        result = self.work.copy()
        for n,i in enumerate(self.indices):
            group,best,visible,changed = self.work[i]
            if changed and self.table.item(n,0).checkState()!=Qt.Checked:
                result[i]=(group,None,visible,False)
            elif best:
                raw=self.table.item(n,6).text()
                if raw == best["text"] and id(group[0]) in getattr(self, "review315", ()):
                    continue
                if self.cleaning is not None:
                    from core.cleaning302 import normalize
                    text=normalize(raw)
                else:text=clean(raw)
                if not text:
                    raise ValueError("Lời thoại trống. Dùng Xóa đã chọn để bỏ dòng.")
                if text!=best["text"]:
                    result[i]=(group,dict(best,text=text,status="approved"),visible,True)
        return result

    def change(self,mode):
        chosen = sorted(self.indices[x.row()] for x in self.table.selectionModel().selectedRows())
        if len(chosen)<(2 if mode in ("merge","duplicate") else 1):
            self.note.setText("Chọn ít nhất hai dòng để gộp." if mode=="merge" else "Hãy chọn dòng.")
            return
        try:
            work = self.collect()
            group = [r for i in chosen for r in work[i][0]]
            active = [r for i in chosen for r in self.expand(work[i])]
            if mode in ("merge","duplicate"):
                if len(active)<2 or len({r["speaker"] for r in active})!=1:
                    raise ValueError("Cần ít nhất hai lời thoại cùng vai. Bỏ dấu Xóa để giữ dòng trước khi gộp.")
                start = min(r["start"] for r in active)
                end = max(r["end"] for r in active)
                # A hidden line must not be covered by a new extended cue.
                set_chosen = set(chosen)
                others = [r["start"] for i,e in enumerate(work) if i not in set_chosen
                          for r in self.expand(e) if start<r["start"]<end]
                if others:
                    end = min(others)
                if mode=="duplicate":
                    if len(active)!=2 or chosen[1]!=chosen[0]+1 or active[-1]["start"]-active[0]["end"]>5:
                        raise ValueError("Chọn hai câu liên tiếp cùng lượt nói trong 5 giây.")
                merged = cue(start,end,active[-1]["text"] if mode=="duplicate" else " ".join(r["text"] for r in active),
                             min(r["confidence"] for r in active),active[0]["speaker"],True)
                merged["source_ids"] = [n for r in group for n in r.get("source_ids", [r["id"]])]
                merged.update(id=active[0]["id"],original=" / ".join(r["original"] for r in group))
                work[chosen[0]] = (group,merged,True,True)
                for i in reversed(chosen[1:]):
                    del work[i]
            else:
                for i in reversed(chosen):
                    g,b,_,_ = work[i]
                    if mode=="delete":
                        work[i]=(g,None,True,True)
                    elif b:
                        work[i]=(g,dict(b,status="approved"),True,True)
            self.work = [(g,b,v,c) for g,b,v,c in work if b is not None or c]
            for g,b,v,c in work:
                if b is None and not c:
                    self.work.extend(([r],r,v,False) for r in g)
            self.work.sort(key=lambda e:e[0][0]["start"])
            self.render()
        except ValueError as exc:
            self.note.setText(str(exc))

    @staticmethod
    def expand(entry):
        g,b,_,changed = entry
        return [b] if b else ([] if changed else g)

    def finish(self):
        try:
            rows = sorted((r for e in self.collect() for r in self.expand(e)),key=lambda r:r["start"])
            m = self.editor.m
            if rows:
                validate(rows,m.require()["duration"])
            elif not m.ask("Xóa toàn bộ lời thoại?"):
                return
            if not self.editor.save_rows3110(rows, self.original):
                self.note.setText(m.status.text())
                return
            if self.cleaning is not None:
                try:
                    from core.cleaning302 import report, learned
                    report(m.workspace.home,"manual",self.cleaning,self.cleaning_cfg)
                    import json,time
                    from core.subtitle_manager import atomic
                    atomic(m.workspace.home/"Cleaning"/"History"/(str(time.time_ns())+".json"),json.dumps({"before":self.original,"after":rows},ensure_ascii=False))
                    learned(self.original,rows,str(m.workspace.home.name))
                except Exception as exc:
                    self.note.setText("Đã lưu transcript • "+str(exc))
            from .workspace import read
            path = m.workspace.home / read(m.workspace.home / "project.json")["transcript"]
            m.status.setText(f"Đã lưu {len(rows)} dòng • {path}")
            self.editor.receipt.setText(m.status.text())
            self.accept()
        except ValueError as exc:
            self.note.setText(str(exc))


class Advanced(QDialog):
    def __init__(self,editor):
        super().__init__(editor)
        self.setWindowTitle("Tạo thẳng MP4 • Giọng AI nâng cao")
        self.resize(520,420)
        s = self.studio = editor.m.studio
        box = QVBoxLayout(self)
        box.addWidget(label(f"{s.backend.currentText()} • Dùng chung với Giọng AI. Đổi bộ đọc và thiết lập tài khoản trong tab Giọng AI."))
        form = QFormLayout()
        box.addLayout(form)
        self.controls = []
        for title,w in [(f"Vai {k}",v) for k,v in s.voices.items()]+[("VieNeu • Số bước",s.nano_mode)]:
            if w is s.nano_mode and s.backend.currentText()!="VieNeu-TTS":
                continue
            c = combo([w.itemText(i) for i in range(w.count())])
            c.setCurrentIndex(w.currentIndex())
            c.setEnabled(w.isEnabled())
            form.addRow(title,c)
            self.controls.append((w.setCurrentIndex,c.currentIndex))
        self.numbers = {}
        for key,title in (("rate","Tốc độ"),("low","Tối thiểu"),("high","Tối đa"),("pitch","Cao độ"),("reach","Mượn mỗi bên (giây)")):
            w = getattr(s,key)
            c = self.numbers[key] = number(w.minimum(),w.maximum(),w.value(),w.singleStep())
            c.setEnabled(w.isEnabled())
            form.addRow(title,c)
            self.controls.append((w.setValue,c.value))
        self.overlap = QCheckBox(s.overlap.text())
        self.overlap.setChecked(s.overlap.isChecked())
        box.addWidget(self.overlap)
        self.note = label("")
        box.addWidget(self.note)
        row(box,btn("Hủy",self.reject),btn("Áp dụng và tạo MP4",self.apply,True))

    def apply(self):
        n = self.numbers
        if not n["low"].value()<=n["rate"].value()<=n["high"].value()<=1.35:
            self.note.setText("Chọn tốc độ trong giới hạn tối thiểu và tối đa 1,35×.")
            return
        for setter,getter in self.controls:
            setter(getter())
        self.studio.overlap.setChecked(self.overlap.isChecked())
        self.accept()
