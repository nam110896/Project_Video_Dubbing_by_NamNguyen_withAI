from .widgets import *
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QDialog, QListWidget, QListWidgetItem, QGroupBox
from core import local229 as store, drive229 as google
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


class Cloud(Page):
    def __init__(self, m):
        super().__init__(m)
        self.pref = QSettings("VietDubPro", "Delivery2210")
        title(self.box, "Google Drive  •  Tài khoản trên máy")
        self.note = label("Đăng nhập Google Drive trên máy tính để tự đồng bộ MP4.")
        self.box.addWidget(self.note)
        row(
            self.box,
            btn("Mở Google Drive trên web", lambda: self.launch(google.WEB)),
            btn("Mở Drive cho máy tính", self.login, True),
            btn("Tải Google Drive", lambda: self.launch(google.DOWNLOAD)),
        )
        title(self.box, "Mở nhanh thư mục trên web")
        self.link = QLineEdit(self.pref.value("web", ""))
        self.link.setPlaceholderText(
            "Tùy chọn • dán link thư mục Phim/Movie trên drive.google.com"
        )
        row(self.box, self.link, btn("Lưu và mở link", self.open_web))
        self.box.addWidget(
            label(
                "Nếu chỉ dùng trình duyệt, mở link rồi kéo MP4 vào cửa sổ Drive. Để tải tự động, thiết lập thư mục đồng bộ bên dưới."
            )
        )
        title(self.box,"Gửi MP4 tới thư mục trên web")
        self.mp4=QLineEdit()
        self.mp4.setReadOnly(True)
        self.mp4.setPlaceholderText("Chọn file MP4 trên máy")
        row(self.box,self.mp4,btn("Chọn MP4",self.choose_mp4),btn("Mở Drive và chọn file",self.browser_upload,True),btn("Upload • rclone",lambda:self.direct("upload")))
        self.tool_note=label("")
        self.box.addWidget(self.tool_note)
        self.tool_status()
        row(self.box,btn("Tải rclone",lambda:self.launch("https://rclone.org/downloads/")),btn("Chọn rclone.exe",self.select_tool),
            btn("Đăng nhập Google",lambda:self.direct("login")),btn("Kiểm tra link",lambda:self.direct("check")))
        self.box.addWidget(label("Tải trực tiếp dùng rclone với quyền Drive. Auto Process dùng thư mục đồng bộ bên dưới."))
        title(self.box, "Thư mục nhận MP4  •  Google Drive cho máy tính")
        self.dest = QLineEdit(self.pref.value("folder", ""))
        self.dest.setPlaceholderText(
            "Chọn thư mục trong File Explorer hoặc dán đường dẫn trên máy"
        )
        self.dest.textEdited.connect(self.invalidate)
        row(self.box, self.dest, btn("Chọn thư mục", self.browse))
        self.box.addWidget(
            label(
                "Chọn đúng tài khoản và thư mục trong My Drive. Tên chứa dấu / có thể hiển thị khác trên Windows. App kiểm tra quyền ghi trên máy. Google Drive phụ trách đồng bộ lên mạng."
            )
        )
        row(
            self.box,
            btn("Kiểm tra và lưu", self.verify, True),
            btn("Mở thư mục", lambda: folder(google.location(self.saved()))),
            btn("Quên vị trí", self.logout),
        )
        self.current = label("")
        self.box.addWidget(self.current)
        self.show_saved()
        row(
            self.box,
            btn("Gửi một MP4", self.pick),
            btn("Cài đặt tải lên", lambda: m.tabs.setCurrentIndex(8)),
        )
        self.box.addStretch()
        group = QGroupBox("Tải file lên Drive  •  lưu riêng trên máy này")
        layout = QVBoxLayout(group)
        row(
            layout,
            combo(["Google Drive"]),
            btn("Drive Connection", lambda: m.tabs.setCurrentIndex(10)),
        )
        self.manual = self.option(
            layout, "manual", "Tải MP4 khi xuất thủ công hoặc PROCESS TO MP4"
        )
        self.auto = self.option(layout, "auto", "Tải MP4 sau Auto Process")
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
        self.quick = QCheckBox("Tải MP4 lên Google Drive sau Auto Process")
        self.quick.setChecked(self.auto.isChecked())
        self.quick.toggled.connect(self.auto.setChecked)
        self.auto.toggled.connect(self.quick.setChecked)
        m.ocr.box.insertWidget(m.ocr.box.count() - 3, self.quick)
        self.manual.toggled.connect(self.require_folder)
        self.auto.toggled.connect(self.require_folder)
        if not self.pref.value("folder", ""):
            self.auto.setChecked(False)
            self.manual.setChecked(False)

    def require_folder(self, on):
        if on and not self.pref.value("folder", ""):
            self.sender().setChecked(False)
            self.m.tabs.setCurrentIndex(10)
            self.note.setText("Kết nối và lưu thư mục trước khi bật tải MP4.")

    def option(self, layout, key, text, on=False):
        w = QCheckBox(text)
        w.setChecked(self.pref.value(key, on, type=bool))
        w.toggled.connect(lambda val: self.pref.setValue(key, val))
        layout.addWidget(w)
        return w

    def launch(self, url):
        QDesktopServices.openUrl(QUrl(url))

    def show_saved(self):
        self.current.setText(
            "Vị trí đã lưu   " + self.pref.value("folder", "Chưa thiết lập")
        )

    def saved(self):
        dest = self.pref.value("folder", "")
        if not dest:
            raise ValueError("Chọn thư mục rồi bấm Kiểm tra và lưu.")
        return dest

    def invalidate(self, *args):
        self.manual.setChecked(False)
        self.auto.setChecked(False)
        self.pref.remove("folder")
        self.pref.remove("identity")
        self.show_saved()
        self.note.setText("Hãy kiểm tra và lưu rồi bật lại tùy chọn tải lên.")

    def open_web(self):
        url = google.web_folder(self.link.text())
        self.pref.setValue("web", url)
        self.launch(url)

    def logout(self):
        if self.m.ask(
            "Quên vị trí, bỏ thông tin đăng nhập cũ của 2.2.9 và tắt tải tự động? Google Drive trên máy vẫn đăng nhập."
        ):
            (google.DATA / "google229.bin").unlink(missing_ok=True)
            self.invalidate()
            self.dest.clear()
            self.link.clear()
            self.pref.remove("web")
            self.pref.remove("tool28")
            (google.DATA/"Drive28"/"rclone.conf").unlink(missing_ok=True)
            (google.DATA/"Drive28"/"rclone.conf.old").unlink(missing_ok=True)
            self.tool_status()
            self.note.setText("Đã quên vị trí.")

    def login(self):
        exe = google.client()
        if exe:
            folder(exe)
            self.note.setText(
                "Bấm biểu tượng Google Drive ở khay hệ thống Windows và đăng nhập đúng tài khoản."
            )
        else:
            self.note.setText(
                "Chưa tìm thấy Google Drive ở vị trí mặc định. Mở từ Start hoặc bấm Tải Google Drive."
            )
            self.launch(google.DOWNLOAD)

    def browse(self):
        places = google.roots()
        start = self.pref.value("folder", "") or (
            str(places[0]) if len(places) == 1 else ""
        )
        path = QFileDialog.getExistingDirectory(
            self, "Chọn thư mục Google Drive đang đồng bộ", start
        )
        if path:
            self.invalidate()
            self.dest.setText(path)
            self.verify()

    def verify(self):
        value = self.dest.text()
        p = google.location(value)
        if not self.m.ask(
            "Xác nhận đây là thư mục được Google Drive đồng bộ đúng tài khoản?\n"
            + str(p)
            + "\n\nApp sẽ thử ghi một tệp tạm. Link web không quyết định nơi tự động gửi MP4."
        ):
            return

        def done(result):
            dest, identity = result
            self.pref.setValue("folder", dest)
            self.pref.setValue("identity", identity)
            protected = self.pref.value("protected", [], type=list)
            if dest not in protected:
                self.pref.setValue("protected", protected + [dest])
            self.dest.setText(dest)
            self.show_saved()
            self.note.setText(
                "Ghi được vào thư mục trên máy • Kiểm tra đồng bộ bằng biểu tượng Drive ở khay hệ thống."
            )

        self.m.run(lambda j: google.verify(value), done)

    def choose_mp4(self):
        path=QFileDialog.getOpenFileName(self,"Chọn MP4",self.m.output.path.text(),"MP4 (*.mp4)")[0]
        if path:self.mp4.setText(path)

    def tool_status(self):
        from core import link28
        path=self.pref.value("tool28","")
        if not link28.ready(path):
            self.tool_note.setText("Chưa chọn rclone.exe • Có thể dùng trình duyệt.")
        elif not (google.DATA/"Drive28"/"rclone.conf").is_file():
            self.tool_note.setText("rclone • Chưa có phiên đăng nhập")
        else:self.tool_note.setText("rclone • Có cấu hình trên máy. Bấm Kiểm tra link để xác minh.")

    def reveal(self,src):
        import os,subprocess
        if os.name=="nt":
            explorer=Path(os.environ.get("SystemRoot",r"C:\Windows"))/"explorer.exe"
            try:
                subprocess.Popen([str(explorer),"/select,",os.path.normpath(str(src))])
                return
            except OSError:pass
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(src.parent))):
            raise ValueError("Mở thư mục chứa MP4 trên máy rồi kéo tệp vào Drive.")

    def browser_upload(self):
        from core import link28
        if not self.mp4.text():
            self.choose_mp4()
            if not self.mp4.text():return
        link,src=link28.browser_target(self.link.text(),self.mp4.text())
        if not QDesktopServices.openUrl(QUrl(link)):
            raise ValueError("Không mở được trình duyệt. Mở link Drive thủ công.")
        self.pref.setValue("web",link)
        self.reveal(src)
        self.note.setText("Chưa tải lên • Kéo MP4 từ Explorer vào Drive. Kiểm tra tài khoản và tệp trùng tên trước khi gửi.")
        self.m.status.setText(self.note.text())

    def select_tool(self):
        path=QFileDialog.getOpenFileName(self,"Chọn rclone.exe","","rclone.exe")[0]
        if path and Path(path).name.lower()=="rclone.exe" and self.m.ask("Chỉ dùng rclone.exe từ nguồn chính thức. Cho phép chạy "+path+"?"):
            self.pref.setValue("tool28",path)
            self.tool_status()
            self.note.setText(path)

    def direct(self,action):
        from core import link28
        exe=self.pref.value("tool28","")
        link=self.link.text().strip()
        path=self.mp4.text()
        if not link28.ready(exe):
            self.tool_status()
            if action=="upload" and self.m.ask("Chưa chọn rclone.exe. Mở Drive và chọn file để kéo thả thủ công?"):
                self.browser_upload()
            else:self.select_tool()
            return
        if action=="login":
            if not self.m.ask("rclone yêu cầu quyền toàn bộ Drive để ghi thư mục có sẵn. Đăng nhập bằng trình duyệt?"):return
            def connected(msg):
                self.tool_status()
                self.note.setText(msg)
            self.m.run(lambda j:link28.login(exe,j),connected,no_retry=True)
            return
        fid=link28.folder_id(link)
        if action=="upload":
            if not path:raise ValueError("Chọn MP4 trước.")
            if not (google.DATA/"Drive28"/"rclone.conf").is_file():
                if self.m.ask("Chưa kết nối rclone. Mở Drive và chọn file để kéo thả thủ công?"):self.browser_upload()
                return
            if not self.m.ask("Upload "+path+" → Google Drive "+fid+"?"):return
        def done(msg):
            self.pref.setValue("web",link)
            self.note.setText(msg)
        self.m.run(lambda j:link28.check(exe,link,j) if action=="check" else link28.upload(exe,link,path,j),done,no_retry=True)

    def pick(self):
        dest = self.saved()
        expected = self.pref.value("identity", "")
        path = QFileDialog.getOpenFileName(
            self, "Chọn MP4", self.m.output.path.text(), "MP4 (*.mp4)"
        )[0]
        if path and self.m.ask("Chép " + Path(path).name + " vào " + dest + "?"):
            from .project16 import local_inputs
            def send(paths):
                self.m.run(lambda j:google.deliver(paths[0],dest,expected,j),self.note.setText,stage="drive",args=dict(file=paths[0]))
            local_inputs(self.m,[path],send)

    def retry_upload(self,file):
        dest=self.pref.value("folder","")
        expected=self.pref.value("identity","")
        if not dest:raise ValueError("Chọn lại thư mục Drive trước khi tiếp tục.")
        if self.m.ask("Chép lại "+str(file)+" vào "+dest+"?"):
            self.m.run(lambda j:google.deliver(file,dest,expected,j),self.note.setText,stage="drive",args=dict(file=file))

    def delivery(self, auto=False):
        return dict(upload=(self.auto if auto else self.manual).isChecked(),
                    clean=self.clean.isChecked())

    def complete(self, path, auto=False, delivery=None):
        m = self.m
        path = Path(path)
        flags = self.delivery(auto) if delivery is None else delivery
        upload = flags["upload"]
        clean = flags["clean"]
        items = m.generated_files.copy()
        old = None
        if clean:
            m.listen.setSource(QUrl())
            if m.player.proxy_mode:
                m.player.player.setSource(QUrl())
                m.player.last_proxy = None
            old = m.tmp
            m.tmp = tempfile.TemporaryDirectory()
        dest = self.pref.value("folder", "")
        expected = self.pref.value("identity", "")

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
            if upload:
                try:
                    if not dest:
                        raise ValueError(
                            "Hãy kết nối và lưu thư mục trong Drive Connection."
                        )
                    result.append(google.deliver(path, dest, expected, j))
                except Exception as e:
                    j.check()
                    raise ValueError(f"MP4 đã lưu tại {path}. Chưa tải lên Drive • {e}") from None
            return result

        def done(lines):
            m.status.setText(lines[-1])
            if upload:
                self.note.setText(lines[-1])
            if m.ask("\n".join(lines) + "\n\nMở thư mục trên máy?"):
                folder(path.parent)

        m.run(work, done,stage="drive" if upload else None,args=dict(file=str(path)))

    def wipe(self):
        m = self.m
        if m.worker or not m.workspace.flush(True):
            return
        roots = {Path.home() / "Videos" / "VietDub", Path(m.output.path.text())}

        excluded = self.pref.value("protected", [], type=list)

        def scan(j):
            j.report(0, "Kiểm kê đầu ra và bộ nhớ đệm…")
            items = store.inventory([x for x in roots if x.is_absolute()])
            j.check()
            return {
                p: v
                for p, v in items.items()
                if not any(google.inside(p, root) for root in excluded)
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
                "Xóa vĩnh viễn các tệp đã chọn và đóng phiên hiện tại. Giữ đầu vào, cấu hình, mô hình và dữ liệu trên Drive. Giữ dữ liệu của lượt đang dở. Muốn bỏ mốc lưu, hãy Hủy lượt đó trước."
            )
        )
        listing = QListWidget()
        listing.setUniformItemSizes(True)
        layout.addWidget(listing)
        items = dict(sorted(items.items(), key=lambda x: -x[1][0][2]))
        for p, (st, k) in items.items():
            entry = QListWidgetItem(f"{k}  •  {st[2]/2**20:.2f} MB  •  {p}", listing)
            entry.setToolTip(str(p))
            entry.setCheckState(Qt.Unchecked if k == "Bản cũ" else Qt.Checked)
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

        listing.itemChanged.connect(update)
        update()
        row(
            layout,
            btn("Chọn hết", lambda: toggle(Qt.Checked)),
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
    m.cloud = Cloud(m)
    m.cutter = Cutter(m)
    for name, page in [("Drive Connection", m.cloud), ("Cắt video", m.cutter)]:
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(page)
        m.tabs.addTab(area, name)
    m.tabs.currentChanged.connect(
        lambda i: m.player.setVisible(i not in (6, 7, 8, 9, 10))
    )
    m.tabs.tabBar().setExpanding(False)
    m.navigation = nav = combo([m.tabs.tabText(i) for i in range(m.tabs.count())])
    nav.setToolTip("Đi nhanh đến công cụ")
    nav.currentIndexChanged.connect(m.tabs.setCurrentIndex)
    m.tabs.currentChanged.connect(nav.setCurrentIndex)
    header = m.centralWidget().layout().itemAt(0).layout()
    header.insertWidget(1, nav)
    header.itemAt(0).widget().setText("Video Dubber Pro   •   2.2.30")
    header.setStretch(0, 3)
    header.setStretch(1, 2)
    for i in (2, 3, 4):
        header.setStretch(i, 1)
    m.setStyleSheet("""
 QMainWindow,QScrollArea,QTabWidget::pane {background:#101924;border:0}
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
 QPushButton:disabled {color:#899bad;background:#1c2938}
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
