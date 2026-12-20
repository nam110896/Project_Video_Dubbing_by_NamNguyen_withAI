from core.export_names import film_from_path, available_file
import json
from PySide6.QtWidgets import QListWidget, QListWidgetItem
from .widgets import *
from core.media21 import inspect, merge
from core.subtitle_manager import atomic, stamp


class Encoding(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "PROCESS TO MP4  /  Compatible Merge")
        self.resolution = combo(
            ["Gốc", "1280x720", "1920x1080", "3840x2160", "720x1280", "1080x1920"]
        )
        self.fps = combo(["Gốc", "24", "25", "30", "50", "60"])
        self.codec = combo(["libx264", "h264_nvenc", "h264_qsv", "h264_amf"])
        self.video = number(200, 100000, 6000, 500, 0)
        self.audio = number(48, 320, 192, 16, 0)
        row(
            self.box,
            label("Khung hình"),
            self.resolution,
            label("FPS"),
            self.fps,
            self.codec,
        )
        row(self.box, label("Video kb/s"), self.video, label("AAC kb/s"), self.audio)

    def config(self):
        return dict(
            resolution=self.resolution.currentText(),
            fps=self.fps.currentText(),
            codec=self.codec.currentText(),
            video=int(self.video.value()),
            audio=int(self.audio.value()),
        )

    def restore(self, c):
        for k in ["resolution", "fps", "codec"]:
            w = getattr(self, k)
            if w.findText(c[k]) < 0:
                raise ValueError("Thiết lập video sai")
            w.setCurrentText(c[k])
        self.video.setValue(c["video"])
        self.audio.setValue(c["audio"])


class Merger(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "Video Merger   /   Ghép theo thứ tự từ trên xuống")
        self.list = QListWidget()
        self.list.setDragDropMode(QAbstractItemView.InternalMove)
        self.list.setDefaultDropAction(Qt.MoveAction)
        self.list.model().rowsMoved.connect(self.renumber)
        self.list.setMinimumHeight(235)
        row(
            self.box,
            btn("Add", self.add),
            btn("Remove", lambda: self.move(0)),
            btn("Move Up", lambda: self.move(-1)),
            btn("Down", lambda: self.move(1)),
            btn("Sort by Name", self.sort),
        )
        self.box.addWidget(self.list)
        self.mode = combo(["Compatible Merge", "Fast Merge"])
        row(
            self.box,
            btn("Save Project", self.save),
            btn("Load Project", self.load),
            btn("Preview", self.preview),
        )
        self.box.addWidget(
            label(
                "Compatible dùng cấu hình trong tab Xuất và rãnh âm đầu tiên. Fast giữ luồng H.264/AAC tương thích."
            )
        )
        row(self.box, self.mode, btn("Merge", self.join, True))
        self.box.addStretch()

    def items(self):
        return [self.list.item(i).data(Qt.UserRole) for i in range(self.list.count())]

    def renumber(self, *a):
        for i, x in enumerate(self.items()):
            self.list.item(i).setText(
                f"{i + 1:02}    {stamp(x['duration'])}    {Path(x['path']).name}    •    {x['codec']}  {x['width']}×{x['height']}  {x['fps']:.2f} fps  {x['audio'] or 'im lặng'}"
            )

    def fill(self, items):
        self.list.clear()
        for x in items:
            it = QListWidgetItem()
            it.setData(Qt.UserRole, x)
            it.setToolTip(x["path"])
            self.list.addItem(it)
        self.renumber()

    def add(self):
        paths = QFileDialog.getOpenFileNames(
            self, "Chọn video", "", "Video (*.mp4 *.mov *.avi *.mkv)"
        )[0]
        if paths:
            self.m.run(
                lambda j: [inspect(p, j) for p in paths],
                lambda x: self.fill(self.items() + x),
            )

    def move(self, d):
        i = self.list.currentRow()
        if i >= 0 and 0 <= i + d < self.list.count():
            x = self.list.takeItem(i)
            if d:
                self.list.insertItem(i + d, x)
                self.list.setCurrentRow(i + d)
            self.renumber()

    def sort(self):
        self.fill(sorted(self.items(), key=lambda x: Path(x["path"]).name.casefold()))

    def preview(self):
        i = self.list.currentRow()
        if i >= 0:
            path = Path(self.items()[i]["path"])
            if not path.is_file():
                raise ValueError("Thiếu " + str(path))
            folder(path)

    def default_name(self):
        items = self.items()
        return film_from_path(items[0]["path"]) if items else "video"

    def save(self):
        p = QFileDialog.getSaveFileName(
            self, "Lưu danh sách", str(available_file(Path(self.m.output.path.text()) / (self.default_name() + "_merge.json"))), "JSON (*.json)"
        )[0]
        if p:
            store.fresh(p)
            atomic(
                p,
                json.dumps(
                    dict(
                        paths=[x["path"] for x in self.items()],
                        mode=self.mode.currentIndex(),
                        encode=self.m.encode.config(),
                    )
                ),
            )

            store.remember(p)

    def load(self):
        p = QFileDialog.getOpenFileName(self, "Mở danh sách", "", "*.json")[0]
        if not p:
            return
        obj = json.loads(Path(p).read_text("utf8"))

        def done(items):
            store.protect(*obj["paths"])
            self.fill(items)
            self.mode.setCurrentIndex(obj["mode"])
            self.m.encode.restore(obj["encode"])

        self.m.run(lambda j: [inspect(p, j) for p in obj["paths"]], done)

    def join(self):
        p = QFileDialog.getSaveFileName(
            self,
            "Ghép MP4",
            str(available_file(Path(self.m.output.path.text()) / (self.default_name() + "_merged.mp4"))),
            "MP4 (*.mp4)",
        )[0]
        if p:
            args = (
                [x["path"] for x in self.items()],
                str(Path(p).with_suffix(".mp4")),
                self.m.encode.config(),
                self.mode.currentIndex() == 1,
            )
            from .project16 import local_inputs
            target=args[1]
            if self.m.workspace.portable and Path(target).parent!=self.m.workspace.portable/"Output":
                if not self.m.ask("Lưu bản ghép vào Output của dự án?"):return
                target=str(available_file(self.m.workspace.portable/"Output"/Path(target).name))
            local_inputs(self.m,args[0],lambda paths:self.execute((paths,target,*args[2:])))

    def execute(self,args):
            self.m.run(
                lambda j: merge(*args, j),
                lambda result: (store.remember(result),self.m.info("Đã kiểm tra • " + str(result))),stage="merge",args=dict(args=args),
            )
