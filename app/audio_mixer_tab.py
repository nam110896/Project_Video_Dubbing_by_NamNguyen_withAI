from .widgets import *
from PySide6.QtWidgets import QSpinBox
import shutil


class Mixer(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "05   Trộn âm thanh")
        self.mode = combo(
            [
                "Chỉ giọng Việt",
                "Trộn theo thời gian lời thoại",
                "MDX • nhân tổng âm (cũ)",
                "Basic • Giọng Việt + tổng gốc",
                "Advanced • MDX tách hai nguồn",
            ]
        )
        self.mode.setCurrentIndex(3)
        self.box.addWidget(self.mode)
        self.levels = {}
        self.percent = {}
        for key, name, value in [
            ("voice", "Giọng Việt", 100),
            ("original", "Tổng âm gốc", 30),
            ("dialog", "Hội thoại gốc", 60),
            ("music", "Nhạc và hiệu ứng", 80),
        ]:
            slider = QSlider(Qt.Horizontal)
            slider.setRange(0, 200)
            slider.setValue(value)
            v = QSpinBox()
            v.setRange(0, 200)
            v.setSuffix(" %")
            v.setMinimumWidth(96)
            v.setValue(value)
            v.setKeyboardTracking(False)
            v.valueChanged.connect(slider.setValue)
            slider.valueChanged.connect(v.setValue)
            self.percent[key] = v
            row(self.box, label(name), slider, v)
            self.levels[key] = slider
        self.fade = number(0, 10, 0.05)
        self.normalize = QCheckBox("Chuẩn hóa đỉnh • luôn giới hạn chống vỡ tiếng")
        self.normalize.setChecked(False)
        self.form(("Mờ đầu và cuối (giây)", self.fade))
        self.box.addWidget(self.normalize)
        self.box.addWidget(
            label(
                "Tách nền cần mô hình UVR-MDX-NET-Inst_HQ_3.onnx riêng. Có thể còn giọng gốc hoặc mất âm nền."
            )
        )
        self.box.addWidget(btn("Nhập mô hình tách nền", self.install))
        row(
            self.box,
            btn("Nghe từ vị trí hiện tại • 15 giây", m.preview_mix, True),
            btn("Dừng nghe", m.listen.stop),
        )
        row(
            self.box,
            btn("Xuất WAV", lambda: m.export("wav")),
            btn("Xuất MP3", lambda: m.export("mp3")),
        )
        self.note = label("")
        self.box.insertWidget(2, self.note)
        for key, w in self.levels.items():
            if key != "voice":
                w.valueChanged.connect(self.activate)
        self.mode.currentIndexChanged.connect(self.change)
        self.change()
        self.box.addStretch()

    def change(self, *a):
        self.note.setText(
            [
                "Chỉnh bất kỳ thanh âm gốc nào để bật lại chế độ trộn.",
                "Tổng âm gốc điều khiển cả hai mức bên dưới. Hội thoại gốc áp dụng trong thời gian có lời, nhạc và hiệu ứng áp dụng ở các khoảng còn lại. Để tách riêng các nguồn, chọn MDX.",
                "Tổng âm gốc điều khiển cả hai nguồn đã tách. Giảm Hội thoại gốc và giữ Nhạc và hiệu ứng để nghe rõ lời Việt.",
                "Basic dùng Giọng Việt và Tổng âm gốc. Hai thanh thành phần không áp dụng.",
                "Advanced dùng giọng Việt, ước lượng hội thoại và nền MDX. Không cộng tổng âm gốc.",
            ][self.mode.currentIndex()]
        )

    def activate(self, *args):
        if self.mode.currentIndex() == 0:
            timed=any(self.sender() is self.levels[k] for k in ("dialog","music"))
            self.mode.setCurrentIndex(1 if timed else 3)

    def install(self):
        from core.separate import check_mdx, MODEL

        p = QFileDialog.getOpenFileName(self, "Inst HQ 3", "", "*.onnx")[0]
        if p:

            def action(j):
                check_mdx(p)
                if Path(p).resolve() != MODEL.resolve():
                    part = MODEL.with_name(MODEL.name + ".part")
                    try:
                        shutil.copyfile(p, part)
                        part.replace(MODEL)
                    finally:
                        part.unlink(missing_ok=True)
                return "Đã xác minh mô hình MDX."

            self.m.run(action, self.m.info)

    def cfg(self):
        return dict(
            mix_version=2,
            mode=self.mode.currentIndex(),
            normalize=self.normalize.isChecked(),
            fade=self.fade.value(),
            **{k: s.value() / 100 for k, s in self.levels.items()},
        )

    def restore(self, c):
        c = dict(c)
        if not c.get("mix_version"):
            if c["mode"] == 2:
                c["original"] = 1
            else:
                c.update(dialog=1, music=1)
        self.fade.setValue(c["fade"])
        self.normalize.setChecked(c["normalize"])
        for k, s in self.levels.items():
            s.setValue(round(c[k] * 100))
        self.mode.setCurrentIndex(c["mode"])
