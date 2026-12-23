from .widgets import *
from PySide6.QtWidgets import QSpinBox
from core.quick24 import original_percent, DEFAULT_ORIGINAL_PCT


def quick_volume_control(spin=None):
    """An exact percentage field with a synchronized slider."""
    if spin is None:
        spin = QSpinBox()
        spin.setRange(0, 100)
        spin.setValue(DEFAULT_ORIGINAL_PCT)
    spin.setSuffix(" %")
    spin.setAccessibleName("Âm gốc khi xuất MP4 nhanh")
    spin.setToolTip("0% tắt âm gốc; 100% giữ âm gốc. Giọng lồng tiếng luôn ở 100%.")
    slider = QSlider(Qt.Horizontal)
    slider.setRange(0, 100)
    slider.setValue(spin.value())
    slider.setAccessibleName("Thanh chỉnh âm gốc khi xuất MP4 nhanh")
    slider.valueChanged.connect(spin.setValue)
    spin.valueChanged.connect(slider.setValue)
    panel = QWidget()
    layout = QHBoxLayout(panel)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addWidget(label("Âm gốc"))
    layout.addWidget(slider, 1)
    layout.addWidget(spin)
    return panel, spin, slider




class Export(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "06   Xuất bản lồng tiếng")
        self.path = QLineEdit(str(Path.home() / "Videos" / "VietDub"))
        self.name = QLineEdit("video")
        self.tracks = combo(["Tạo từ các câu trong bộ nhớ đệm"])
        row(self.box, label("Bản đọc khi xuất thủ công"), self.tracks,
            btn("Chọn MP3", self.pick_track), btn("Tải lại danh sách", self.refresh_tracks))
        self.box.addWidget(label("Chọn MP3 chỉ có giọng, đã căn theo phim. Giữ tệp .timing.json cạnh MP3 để kiểm tra lời thoại."))
        self.tracks.currentIndexChanged.connect(lambda *_: self.tracks.setToolTip(str(self.tracks.currentData() or "")))
        self.quality = combo(
            ["Giữ H.264 nếu có • tự động", "H.264 • CRF 18", "H.264 • CRF 23"]
        )
        self.mp4_mode = combo(["Bình thường • Theo cài đặt", "Nhanh • Âm gốc tùy chỉnh + Lồng tiếng 100%"])
        self.form(("Chế độ xuất MP4", self.mp4_mode))
        self.quick_volume_panel, self.quick_original_pct, self.quick_volume_slider = quick_volume_control()
        self.box.addWidget(self.quick_volume_panel)
        self.mode_note = label("")
        self.box.addWidget(self.mode_note)
        self.fast = QCheckBox("AAC gọn cho lời thoại • Stereo 24 kHz, 128 kb/s")
        self.fast.setChecked(False)
        self.box.addWidget(self.fast)
        self.box.addWidget(
            label(
                "Khi tắt AAC gọn, tab Xuất dùng 44,1 kHz, 192 kb/s. Bộ giới hạn âm lượng giúp tránh vỡ tiếng."
            )
        )
        self.delogo = QCheckBox("Làm mờ watermark trong MP4 • Mã hóa lại video")
        self.box.addWidget(self.delogo)
        self.mask_info = label("")
        self.box.addWidget(self.mask_info)
        self.delogo.setEnabled(False)
        row(self.box, self.path, btn("Thư mục", self.select))
        self.form(("Tên phim", self.name), ("Chất lượng", self.quality))
        self.box.addWidget(
            label(
                "Xuất vào thư mục tên phim: tên phim_VI.mp4 và tên phim_transcript.txt. Nếu trùng, tạo thư mục mới có số thứ tự."
            )
        )
        row(
            self.box,
            btn("Chọn cách trộn âm", lambda: m.tabs.setCurrentIndex(4)),
            btn("Chỉ xuất SRT", m.editor.write),
        )
        row(
            self.box,
            btn("Xuất MP4", lambda: m.export("mp4"), True),
            btn("Hoàn tất và dọn dẹp", m.reset_process),
            btn("Mở thư mục", self.open),
        )
        self.last = None
        self.box.addStretch()
        self.mp4_mode.currentIndexChanged.connect(self.update_mode)
        self.quick_original_pct.valueChanged.connect(self.update_mode)
        self.update_mode()

    def update_mode(self,*args):
        quick = self.mp4_mode.currentIndex()==1
        self.quality.setEnabled(not quick)
        self.quick_volume_panel.setEnabled(quick)
        self.quick_volume_panel.setVisible(quick)
        self.mode_note.setText(
            f"Âm gốc {self.quick_original_pct.value()}% + giọng 100%. Tự lưu âm thanh mỗi 5 phút phim và dùng lại khi xuất tiếp. Giữ hình H.264, HEVC hoặc AV1 khi tương thích."
            if quick else "Dùng thông số trộn âm và mã hóa đã chọn. Các thiết lập vẫn được giữ khi chuyển chế độ.")

    def restore_mp4_mode(self, state):
        self.quick_original_pct.setValue(original_percent(state))
        self.mp4_mode.setCurrentIndex(int(bool(state.get("quick_mp4", False))))


    def refresh_tracks(self, path=None):
        from core.export_names import safe_name
        path = path or self.tracks.currentData()
        name = safe_name(self.name.text().strip().removesuffix(".mp4"))
        folder = Path(self.path.text()) / name
        self.tracks.clear()
        self.tracks.addItem("Dùng bộ nhớ đệm theo cài đặt giọng", None)
        if folder.is_dir():
            for item in sorted(folder.glob("*.mp3")):
                if item.name.startswith(name+"_") and item.with_suffix(".timing.json").is_file():
                    self.tracks.addItem(item.name, str(item))
        if path:
            if self.tracks.findData(str(path)) < 0:
                self.tracks.addItem(Path(path).name, str(path))
            self.tracks.setCurrentIndex(self.tracks.findData(str(path)))
        self.tracks.setToolTip(str(path or ""))

    def pick_track(self):
        p, _ = QFileDialog.getOpenFileName(self, "Chọn bản đọc", self.path.text(), "MP3 (*.mp3)")
        if p:
            from .project16 import local_inputs
            local_inputs(self.m,[p],lambda paths:self.refresh_tracks(paths[0]))

    def select(self):
        if self.m.workspace.portable:
            folder(self.m.workspace.portable/"Output")
            return
        path = QFileDialog.getExistingDirectory(self, "Lưu vào", self.path.text())
        if path:
            self.path.setText(path)
            self.m.workspace.remember_folder(path)
            self.last = None

    def open(self):
        p = self.last or Path(self.path.text())
        p.mkdir(parents=True, exist_ok=True)
        folder(p)
