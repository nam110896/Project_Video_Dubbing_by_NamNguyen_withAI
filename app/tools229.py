from .widgets import *
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QDialog, QListWidget, QListWidgetItem, QGroupBox
from core import local229 as store
from core.trim229 import trim
from core.export_names import available_file
import tempfile


class Cutter(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "Cắt video")
        self.note = label("Mở video, kéo thanh phát đến vị trí cần cắt và đặt hai mốc.")
        self.box.addWidget(self.note)
        self.a = QLineEdit("00:00:00.000")
        self.b = QLineEdit()
        for field, caption in [(self.a, "Bắt đầu"), (self.b, "Kết thúc")]:
            field.setPlaceholderText("giờ:phút:giây.mili giây")
            row(
                self.box,
                label(caption),
                field,
                btn("Lấy mốc hiện tại", lambda f=field: f.setText(self.clock(m.now()))),
                btn("Xem", lambda f=field: self.seek(f)),
            )
            field.textChanged.connect(self.update_length)
        self.length = label("")
        self.box.addWidget(self.length)
        self.mode = combo(
            ["Chính xác • H.264 / AAC", "Nhanh • sao chép luồng, có thể lệch mốc"]
        )
        self.form(("Cách cắt", self.mode))
        self.box.addWidget(
            label(
                "Chế độ nhanh có thể bắt đầu từ khung hình chính trước đó. Nếu video không tương thích MP4, hãy dùng chế độ chính xác."
            )
        )
        row(
            self.box,
            btn("Mở video", m.choose),
            btn("Toàn bộ video", self.reset),
            btn("Cắt và lưu MP4", self.save, True),
        )
        self.box.addStretch()

    def clock(self, t):
        h, t = divmod(round(t * 1000), 3600000)
        minute, t = divmod(t, 60000)
        return f"{h:02}:{minute:02}:{t//1000:02}.{t%1000:03}"

    def read(self, f):
        a = f.text().strip().replace(",", ".").split(":")
        if len(a) == 4:
            a = a[:2] + [a[2] + "." + a[3]]
        try:
            h, m, s = a
            if (
                not h.isdigit()
                or not m.isdigit()
                or not 0 <= int(m) < 60
                or not 0 <= float(s) < 60
            ):
                raise ValueError
            return int(h) * 3600 + int(m) * 60 + float(s)
        except (ValueError, OverflowError):
            raise ValueError("Nhập mốc dạng 00:02:15.203")

    def update_length(self):
        try:
            d = self.read(self.b) - self.read(self.a)
            self.length.setText(
                "Thời lượng đoạn cắt   " + self.clock(d)
                if d > 0
                else "Điểm cuối phải sau điểm đầu."
            )
        except (ValueError, OverflowError):
            self.length.setText("Ví dụ   00:02:15.203")

    def seek(self, f):
        self.m.require()
        self.m.player.pause()
        self.m.player.seek.setValue(round(self.read(f) * 1000))
        self.m.player.scrub(self.m.player.seek.value())

    def reset(self):
        v = self.m.require()
        self.note.setText(Path(v["path"]).name + "   •   " + self.clock(v["duration"]))
        self.a.setText(self.clock(0))
        self.b.setText(self.clock(v["duration"]))

    def save(self):
        v = self.m.require()
        a = self.read(self.a)
        b = self.read(self.b)
        fast = self.mode.currentIndex() == 1
        if not 0 <= a < b <= v["duration"] + 0.001:
            raise ValueError("Mốc cắt nằm ngoài video hoặc không đúng thứ tự.")
        p = QFileDialog.getSaveFileName(
            self,
            "Lưu đoạn cắt",
            str(
                available_file(
                    Path(self.m.output.path.text())
                    / (Path(v["path"]).stem + "_trim.mp4")
                )
            ),
            "MP4 (*.mp4)",
        )[0]
        if p:
            if self.m.workspace.portable and Path(p).parent!=self.m.workspace.portable/"Output":
                if not self.m.ask("Lưu đoạn cắt vào Output trong dự án để dùng trên máy khác?"):return
                p=str(available_file(self.m.workspace.portable/"Output"/Path(p).name))
            self.execute(a,b,p,fast)
    def execute(self,a,b,p,fast):
            v=self.m.require()
            self.m.run(
                lambda j: trim(v, a, b, Path(p).with_suffix(".mp4"), fast, j),
                lambda x: self.m.info("Đã cắt " + self.clock(x[1]) + "\n" + str(x[0])),stage="trim",args=dict(a=a,b=b,p=p,fast=fast),
            )


class Storage:
    def __init__(self,m):
        self.m=m
        self.pref=QSettings("VietDubPro","Delivery2210")
        group=QGroupBox("Lưu trữ và khôi phục")
        layout=QVBoxLayout(group)
        self.release=self.option(layout,"release31","Giải phóng RAM sau khi xuất thành công",True)
        self.retry=number(0,5,self.pref.value("retries31",3,type=int),1,0)
        self.retry.valueChanged.connect(lambda v:self.pref.setValue("retries31",int(v)))
        row(layout,label("Tự thử lại sau 20 giây • số lần tối đa (0 để tắt)"),self.retry)
        self.clean = self.option(
            layout, "clean", "Dọn đệm giọng, OCR và xem thử sau khi xuất MP4", True
        )
        layout.addWidget(
            label("Giữ phim và bản đọc đã xuất. Tạo lại giọng có thể phát sinh phí.")
        )
        wipe = btn("Vệ sinh bộ nhớ", self.wipe)
        wipe.setObjectName("wipe")
        row(
            layout, wipe, label("Xem trước đầu ra, bản nháp và bộ đệm sẽ xóa trên máy.")
        )
        m.options.box.insertWidget(3, group)
        m.output.box.insertLayout(3,actions:=QHBoxLayout())
        actions.addWidget(btn("Quét sạch • Chọn tệp cần dọn",self.wipe))
        actions.addWidget(
            btn("Kiểm tra và đồng bộ lại bản đọc",self.sync_track))

    def sync_track(self):
        m=self.m
        from core import narration
        track=m.output.tracks.currentData()
        if not track:raise ValueError("Chọn bản đọc MP3 trong tab Xuất.")
        rows=m.editor.rows()
        video=m.require()
        try:narration.verify(track,rows)
        except ValueError as e:
            if m.output.mp4_mode.currentIndex()==1:
                m.info(str(e)+"\nBấm Xuất MP4 để chọn ghép trực tiếp bản MP3 này. App sẽ kiểm tra thời lượng trước khi ghép.")
                return
            if m.ask(str(e)+"\nCăn lại từ các đoạn giọng còn khớp và tạo đoạn thiếu? Giữ bản MP3 cũ."):
                m.output.tracks.setCurrentIndex(0)
                m.generate(False)
            return
        m.run(lambda j:narration.selected(track,rows,video,j),lambda _:m.info("Bản đọc khớp thời lượng phim." if not Path(track).with_suffix(".timing.json").exists() else "Bản đọc khớp lời thoại và thời gian."))

    def option(self, layout, key, text, on=False):
        w = QCheckBox(text)
        w.setChecked(self.pref.value(key, on, type=bool))
        w.toggled.connect(lambda val: self.pref.setValue(key, val))
        layout.addWidget(w)
        return w

    def delivery(self,auto=False):
        return dict(clean=self.clean.isChecked())

    def complete(self, path, auto=False, delivery=None):
        m = self.m
        path = Path(path)
        flags = self.delivery(auto) if delivery is None else delivery
        if getattr(m,"background30",False):
            if not path.is_file() or not path.stat().st_size:raise ValueError("MP4 chưa hoàn tất")
            m.result30=str(path)
            # Only remove current-run artifacts after export success. Check pending references again.
            flags=dict(flags,clean=flags.get("clean",False) and not m.workspace.portable)
        release=self.release.isChecked()
        clean = flags.get("clean",False) and path.is_file() and path.stat().st_size>0
        items = m.generated_files.copy()
        old = None
        if clean:
            m.listen.setSource(QUrl())
            if m.player.proxy_mode:
                m.player.player.setSource(QUrl())
                m.player.last_proxy = None
            old = m.tmp
            m.tmp = tempfile.TemporaryDirectory()
        def work(j):
            result = ["MP4 đã lưu trên máy", str(path)]
            if clean:
                try:
                    old.cleanup()
                    deleted, failed = store.remove(store.inventory(session=items))
                    for p in deleted:
                        m.generated_files.pop(p, None)
                    result.append(
                        f"Đã dọn {len(deleted)} tệp đệm • Còn lỗi {len(failed)}"
                    )
                except Exception:
                    result.append("Chưa dọn hết bộ đệm.")
            if release:
                from core.performance18 import release as free_ram
                try:free_ram()
                except Exception:result.append("MP4 đã lưu. Chưa giải phóng hết RAM.")
            return result

        def done(lines):
            m.status.setText(lines[-1])
            if m.ask("\n".join(lines) + "\n\nMở thư mục trên máy?"):
                folder(path.parent)

        m.run(work, done,no_retry=True)

    def wipe(self):
        m = self.m
        if getattr(m,"dashboard_protected",lambda:False)():raise ValueError("Hãy hoàn tất hoặc gỡ các lượt trong Queue trước khi vệ sinh toàn bộ.")
        if m.worker or not m.workspace.flush(True):
            return
        roots = {Path.home() / "Videos" / "VietDub", Path(m.output.path.text())}

        excluded = self.pref.value("protected", [], type=list)

        portable=m.workspace.portable
        def scan(j):
            j.report(0, "Kiểm kê đầu ra và bộ nhớ đệm…")
            items = store.inventory([x for x in roots if x.is_absolute()])
            if portable:items.update(store.portable_cache(portable))
            j.check()
            return {
                p: v
                for p, v in items.items()
                if not any(p.resolve().is_relative_to(Path(root).resolve()) for root in excluded)
            }

        m.run(scan, self.confirm_wipe,no_retry=True)

    def confirm_wipe(self, items):
        m = self.m
        d = QDialog(m)
        d.setWindowTitle("Vệ sinh bộ nhớ")
        d.resize(760, 480)
        layout = QVBoxLayout(d)
        layout.addWidget(
            label(
                "Xóa vĩnh viễn các tệp đã chọn và đóng phiên hiện tại. Giữ đầu vào, cấu hình, mô hình và từ điển. Giữ dữ liệu của lượt đang dở. Muốn bỏ mốc lưu, hãy Hủy lượt đó trước."
            )
        )
        listing = QListWidget()
        listing.setUniformItemSizes(True)
        layout.addWidget(listing)
        items = dict(sorted(items.items(), key=lambda x: -x[1][0][2]))
        for p, (st, k) in items.items():
            entry = QListWidgetItem(f"{k}  •  {st[2]/2**20:.2f} MB  •  {p}", listing)
            entry.setToolTip(str(p))
            entry.setCheckState(Qt.Checked if k=="Đệm" else Qt.Unchecked)
        summary = label("")
        layout.addWidget(summary)

        def selected():
            return {
                p: items[p]
                for i, p in enumerate(items)
                if listing.item(i).checkState() == Qt.Checked
            }

        def update(*_):
            chosen = selected()
            summary.setText(
                f"{len(chosen)} / {len(items)} tệp   •   {sum(st[2] for st,k in chosen.values())/2**20:.1f} MB"
            )

        def toggle(state):
            listing.blockSignals(True)
            for i in range(listing.count()):
                listing.item(i).setCheckState(state)
            listing.blockSignals(False)
            update()

        def choose(session):
            listing.blockSignals(True)
            for i,(p,(_,kind)) in enumerate(items.items()):
                take=(p in m.generated_files or kind=="Đệm dự án") if session else kind=="Đệm"
                listing.item(i).setCheckState(Qt.Checked if take else Qt.Unchecked)
            listing.blockSignals(False)
            update()

        listing.itemChanged.connect(update)
        update()
        row(
            layout,
            btn("Chỉ đệm",lambda:choose(False)),
            btn("Phiên hiện tại",lambda:choose(True)),
            btn("Chọn hết cả đầu ra", lambda: toggle(Qt.Checked)),
            btn("Bỏ chọn", lambda: toggle(Qt.Unchecked)),
            btn("Hủy", d.reject),
            btn("Xóa đã chọn", d.accept),
        )
        if (
            d.exec()
            and selected()
            and m.ask(
                "Xóa vĩnh viễn dữ liệu đã chọn?\n"
                + summary.text()
                + "\nĐóng phiên và dọn bản xem thử. Không thể hoàn tác."
            )
        ):
            m.reset_process(selected())


def install(m):
    m.storage = Storage(m)
    m.cutter = Cutter(m)
    for name, page in [("Cắt video", m.cutter)]:
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(page)
        m.tabs.addTab(area, name)
    m.tabs.currentChanged.connect(
        lambda i: m.player.setVisible(i not in (6, 7, 8, 9))
    )
    m.tabs.tabBar().setExpanding(False)
    m.navigation = nav = combo([m.tabs.tabText(i) for i in range(m.tabs.count())])
    nav.setToolTip("Đi nhanh đến công cụ")
    nav.currentIndexChanged.connect(m.tabs.setCurrentIndex)
    m.tabs.currentChanged.connect(nav.setCurrentIndex)
    header = m.centralWidget().layout().itemAt(0).layout()
    header.insertWidget(1, nav)
    header.itemAt(0).widget().setText("Video Dubber Pro   •   3.1.11")
    header.setStretch(0, 3)
    header.setStretch(1, 2)
    for i in (2, 3, 4):
        header.setStretch(i, 1)
    m.setStyleSheet("""
 QMainWindow,QDialog,QScrollArea,QTabWidget::pane {background:#101924;border:0}
 QMenu {background:#172838;color:#e2edf7} QMenu::item:selected {background:#08796e}
 QWidget {color:#e2edf7;font-size:13px}
 QScrollArea > QWidget > QWidget,QGroupBox {background:#162231}
 QGroupBox {border:1px solid #354962;border-radius:9px;margin-top:14px;padding:13px 6px 6px}
 QGroupBox::title {subcontrol-origin:margin;left:10px;color:#7ddccb}
 QLabel#brand {color:#eaf4ff;font-size:17px;font-weight:700}
 QLabel#head {color:#71ded2;font-weight:600;font-size:16px;padding:5px 0}
 QPushButton,QComboBox,QSpinBox,QDoubleSpinBox,QLineEdit {border:1px solid #405572;border-radius:6px;padding:6px 8px;background:#1d3045;min-height:19px}
 QPushButton:hover,QTabBar::tab:hover {background:#294865}
 QPushButton#primary {background:#086960;border-color:#299d90;color:white;font-weight:600}
 QPushButton#primary:hover {background:#098177}
 QPushButton#wipe {color:#ffc7be;background:#49272f;border-color:#98515b}
 QPushButton:disabled,QPushButton#primary:disabled {color:#899bad;background:#1c2938;border-color:#405572}
 QLineEdit:focus,QComboBox:focus,QPushButton:focus {border:1px solid #5cd4c6}
 QTabBar::tab {background:#152538;color:#aec1d4;padding:10px 12px;border-bottom:3px solid transparent}
 QTabBar::tab:selected {color:#a2fff1;background:#1a3844;border-bottom:3px solid #4bd7c0}
 QTableWidget,QListWidget,QPlainTextEdit,QAbstractItemView {background:#101d2a;color:#e1edf6;selection-background-color:#236158;gridline-color:#304157}
 QHeaderView::section {background:#22354b;color:#dae8f6;padding:5px}
 QProgressBar {background:#1c2d40;border:0;border-radius:5px;text-align:center;min-height:17px}
 QProgressBar::chunk {background:#107b71;border-radius:5px}
 QCheckBox {spacing:8px;padding:3px}
 QTabBar QToolButton {background:#2a485e;color:white;border:1px solid #36546e}
 """)
