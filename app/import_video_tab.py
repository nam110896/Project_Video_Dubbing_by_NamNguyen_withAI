from .widgets import *
from core.frame_stream import still, FFMPEG, stream
from PySide6.QtCore import QProcess
import time
from core.ocr_engine import OCR

from core.subtitle_manager import stamp


class Canvas(QWidget):
    changed = Signal()
    pressed = Signal()

    def __init__(self):
        super().__init__()
        self.setMinimumSize(300, 180)
        self.image = QImage()
        self.message = "Kéo video vào đây"
        self.setCursor(Qt.CrossCursor)
        self.roi = (0, 0.75, 1, 1)
        self.masks = []
        self.marking = False
        self.pending = None
        self.confirmed = False
        self.anchor = None
        self.area = QRect()

    def frame(self, f):
        if f.isValid():
            image = f.toImage()
            if not image.isNull():
                self.image = image
                self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#080d17"))
        if self.image.isNull():
            p.setPen(QColor("#becde5"))
            p.drawText(self.rect(), Qt.AlignCenter, self.message)
        else:
            self.area = QRect(
                QPoint(), self.image.size().scaled(self.size(), Qt.KeepAspectRatio)
            )
            self.area.moveCenter(self.rect().center())
            p.drawImage(self.area, self.image)
            x, y, r, b = self.roi
            a = self.area
            p.setPen(QPen(QColor("#4ebaff"), 2))
            p.setBrush(QColor(26, 115, 247, 30))
            p.drawRect(
                QRect(
                    int(a.x() + x * a.width()),
                    int(a.y() + y * a.height()),
                    int((r - x) * a.width()),
                    int((b - y) * a.height()),
                )
            )
            p.setPen(QPen(QColor("#ff9552"), 2))
            p.setBrush(QColor(12, 8, 4, 175))
            for l, t, r, b in self.masks + ([self.pending] if self.pending else []):
                p.drawRect(
                    QRect(
                        a.x() + round(l * a.width()),
                        a.y() + round(t * a.height()),
                        round((r - l) * a.width()),
                        round((b - t) * a.height()),
                    )
                )
        p.end()

    def mousePressEvent(self, e):
        pos = e.position().toPoint()
        if self.area.contains(pos):
            self.pressed.emit()
            self.anchor = pos

    def mouseMoveEvent(self, e):
        if self.anchor is None:
            return
        a = self.area
        b = QRect(self.anchor, e.position().toPoint()).normalized().intersected(a)
        if self.marking:
            self.pending = None
            if b.width() >= 4 and b.height() >= 4:
                self.pending = (
                    (b.left() - a.x()) / a.width(),
                    (b.top() - a.y()) / a.height(),
                    (b.right() + 1 - a.x()) / a.width(),
                    (b.bottom() + 1 - a.y()) / a.height(),
                )
            self.update()
            return
        if b.width() > 20 and b.height() > 12:
            self.confirmed = True
            self.roi = (
                (b.left() - a.x()) / a.width(),
                (b.top() - a.y()) / a.height(),
                (b.right() + 1 - a.x()) / a.width(),
                (b.bottom() + 1 - a.y()) / a.height(),
            )
            self.update()

    def mouseReleaseEvent(self, e):
        self.mouseMoveEvent(e)
        if self.anchor is not None:
            if self.marking and self.pending:
                self.masks.append(self.pending)
                self.pending = None
                self.marking = False
                self.update()
            self.changed.emit()
        self.anchor = None


class Player(Page):
    def __init__(self, m):
        super().__init__(m)
        self.view = Canvas()
        self.box.addWidget(self.view, 1)
        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.sink = QVideoSink(self)
        self.sink.videoFrameChanged.connect(self.live)
        self.player.setVideoSink(self.sink)
        self.seek = QSlider(Qt.Horizontal)
        self.box.addWidget(self.seek)
        self.info = label("Chưa chọn video")
        self.time = label("00:00:00,000")
        self.play = btn("Phát / Dừng", self.toggle)
        row(self.box, self.play, self.time, btn("Lấy lại hình", self.refresh))
        self.box.addWidget(self.info)
        self.video = None
        self.stop_at = None
        self.last_live = 0
        self.pending = None
        self.decoder = QProcess(self)
        self.decoder.finished.connect(self.decoded)
        self.decoder.errorOccurred.connect(self.failed)
        self.generation = 0
        self.request = None
        self.debounce = QTimer(self)
        self.debounce.setSingleShot(True)
        self.debounce.timeout.connect(self.request_frame)
        self.seek.sliderMoved.connect(self.scrub)
        self.seek.sliderReleased.connect(lambda: self.scrub(self.seek.value()))
        self.seek.actionTriggered.connect(
            lambda _: self.scrub(self.seek.sliderPosition())
        )
        self.player.positionChanged.connect(self.tick)
        self.player.errorOccurred.connect(lambda *_: self.refresh())
        self.view.pressed.connect(self.pause)
        self.proxy_mode = False
        self.proxy = None
        self.base_ms = 0
        self.active = False
        self.last_proxy = None
        self.player.mediaStatusChanged.connect(self.media_status)

    def media_status(self, status):
        if not self.proxy_mode or not self.active:
            return
        if status == QMediaPlayer.EndOfMedia:
            self.active = False
            self.seek.setValue(min(self.seek.maximum(), self.base_ms + 20000))
            if self.seek.value() < self.seek.maximum() - 100 and (
                self.stop_at is None or self.seek.value() < self.stop_at
            ):
                QTimer.singleShot(0, self.next_chunk)
            else:
                self.stop_at = None

    def next_chunk(self):
        if self.video and self.proxy_mode and not self.m.worker and self.proxy is None:
            self.start_play()

    def pause(self):
        if self.proxy is not None:
            p, self.proxy = self.proxy, None
            p.kill()
            p.waitForFinished(1200)
            p.deleteLater()
        if self.player.isPlaying():
            self.player.pause()
        self.play.setText("Phát / Dừng")

    def start_play(self):
        if not self.video:
            return
        if not self.proxy_mode:
            self.player.play()
            return
        if self.seek.value() >= self.seek.maximum() - 45:
            self.seek.setValue(0)
        at = self.seek.value()
        if self.active and abs(at - (self.player.position() + self.base_ms)) < 50:
            self.player.play()
            return
        self.active = False
        self.player.setSource(QUrl())
        self.base_ms = at
        if self.last_proxy:
            try:
                self.last_proxy.unlink(missing_ok=True)
            except OSError:
                pass
        import uuid

        self.last_proxy = Path(self.m.tmp.name) / (uuid.uuid4().hex + ".mp4")
        self.proxy = QProcess(self)
        self.proxy.finished.connect(self.proxy_ready)
        self.play.setText("Đang tải • Dừng")
        self.proxy.start(
            FFMPEG,
            [
                "-v",
                "error",
                "-nostdin",
                "-ss",
                str(at / 1000),
                "-i",
                self.video["path"],
                "-t",
                "20",
                "-map",
                "0:" + str(self.video["index"]),
                "-map",
                "0:a:0?",
                "-vf",
                "scale='min(854,iw)':-2,pad=ceil(iw/2)*2:ceil(ih/2)*2",
                "-pix_fmt",
                "yuv420p",
                "-c:v",
                "libx264",
                "-preset",
                "ultrafast",
                "-crf",
                "24",
                "-c:a",
                "aac",
                str(self.last_proxy),
            ],
        )

    def proxy_ready(self, code, *args):
        if self.sender() != self.proxy:
            return
        self.proxy.deleteLater()
        self.proxy = None
        self.play.setText("Phát / Dừng")
        if code or not self.last_proxy.exists():
            self.m.status.setText("Không phát được đoạn thử. Hãy tua để xem hình tĩnh.")
            return
        self.player.setSource(QUrl.fromLocalFile(str(self.last_proxy)))
        self.active = True
        self.player.play()

    def live(self, f):
        if self.player.isPlaying() and f.isValid():
            frame = f.toImage()
            if not frame.isNull():
                self.last_live = time.monotonic()
                self.view.image = frame
                self.view.update()

    def scrub(self, ms):
        if not self.video:
            return
        self.pause()
        if self.proxy_mode:
            self.active = False
        else:
            self.player.setPosition(ms)
        self.seek.setValue(ms)
        self.time.setText(stamp(ms / 1000))
        self.debounce.start(110)

    def refresh(self):
        if self.video:
            self.pause()
            self.request_frame()

    def request_frame(self):
        if self.video is None:
            return
        self.pending = (self.generation, self.seek.value())
        if self.decoder.state() == QProcess.NotRunning:
            self.launch()

    def launch(self):
        if not self.pending:
            return
        self.request, self.pending = self.pending, None
        self.decoder.start(FFMPEG, still(self.video, self.request[1] / 1000))

    def failed(self, code):
        if code == QProcess.FailedToStart:
            self.view.message = "Thiếu FFmpeg • Hãy cài lại ứng dụng."
            self.view.update()

    def decoded(self, *args):
        data = bytes(self.decoder.readAllStandardOutput())
        self.decoder.readAllStandardError()
        if self.request and self.request[0] == self.generation:
            img = QImage.fromData(data, "PNG")
            if not img.isNull():
                if (
                    not self.player.isPlaying()
                    or time.monotonic() - self.last_live > 0.55
                ):
                    self.view.image = img
                    self.view.update()
            elif self.view.image.isNull():
                self.view.message = "Không đọc được khung này. Hãy tua tới cảnh khác."
                self.view.update()
        if self.pending:
            QTimer.singleShot(0, self.launch)

    def shutdown(self):
        self.pause()
        self.active = False
        self.video = None
        self.player.setSource(QUrl())
        self.pending = None
        self.debounce.stop()
        self.player.stop()
        if self.decoder.state() != QProcess.NotRunning:
            self.decoder.kill()
            self.decoder.waitForFinished(1200)

    def tick(self, ms):
        if self.proxy_mode:
            if not self.active:
                return
            ms += self.base_ms
        if not self.seek.isSliderDown():
            self.seek.setValue(ms)
        self.time.setText(stamp(ms / 1000))
        if (
            not self.player.isPlaying()
            and not self.seek.isSliderDown()
            and not self.proxy_mode
        ):
            self.debounce.start(120)
        elif (
            time.monotonic() - self.last_live > 0.55
            and self.decoder.state() == QProcess.NotRunning
        ):
            self.request_frame()
        if self.stop_at is not None and ms >= self.stop_at:
            self.stop_at = None
            self.player.pause()

    def toggle(self):
        self.stop_at = None
        self.pause() if self.proxy is not None or self.player.isPlaying() else self.start_play()

    def load(self, v):
        self.pause()
        self.active = False
        self.player.setSource(QUrl())
        self.proxy_mode = v["codec"] == "av1"
        self.stop_at = None
        self.seek.setRange(0, round(v["duration"] * 1000))
        self.info.setText(
            f"{Path(v['path']).name}\n{v['width']} × {v['height']}   •   {v['fps']:.2f} fps   •   {stamp(v['duration'])}\n{v['codec']}  /  {v['audio'] or 'Không âm thanh'}   •   {v['size'] / 1048576:.1f} MB"
        )
        self.generation += 1
        self.video = v
        self.view.image = QImage()
        self.view.area = QRect()
        self.view.message = "Đang tải khung hình…"
        self.view.update()
        self.seek.setValue(0)
        self.time.setText(stamp(0))
        if not self.proxy_mode:
            self.player.setSource(QUrl.fromLocalFile(v["path"]))
        self.request_frame()


class Import(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "01   Chọn video")
        self.box.addWidget(
            label(
                "MP4, MKV, MOV, AVI, M4V hoặc WebM. Đọc phụ đề trên hình hoặc lấy phụ đề văn bản có sẵn."
            )
        )
        row(self.box, btn("Chọn video", m.choose, True), btn("Mở dự án", m.reopen))
        from . import defaults

        row(
            self.box,
            btn("Lưu mặc định", lambda: defaults.store(m), True),
            btn("Nhập cấu hình TXT", lambda: defaults.import_file(m)),
            btn("Xuất cấu hình TXT", lambda: defaults.export_file(m)),
        )
        self.box.addWidget(
            label(
                "Áp dụng cho video mới • Vùng chữ, vùng né watermark, OCR, AI cục bộ và trộn âm. Dự án đã lưu giữ vùng riêng."
            )
        )
        title(self.box, "Vùng phụ đề")
        self.box.addWidget(
            label(
                "Tạm dừng tại cảnh có chữ. Kéo chuột trên khung hình để vẽ vùng xanh bao quanh cả hai dòng."
            )
        )
        row(
            self.box,
            btn("Phân tích vùng", self.auto),
            btn("25% dưới", lambda: self.set_roi((0, 0.75, 1, 1))),
        )
        title(self.box, "Watermark • Bỏ qua khi đọc chữ")
        self.mark = btn("Khoanh watermark", self.toggle_mask, True)
        self.mark.setCheckable(True)
        self.undo_mask = btn("Bỏ vùng cuối", lambda: self.remove_mask(False))
        self.clear_masks = btn("Xóa hết vùng che", lambda: self.remove_mask(True))
        row(self.box, self.mark, self.undo_mask, self.clear_masks)
        self.mask_note = label(
            "Kéo sát logo hoặc link. Khung cam được che trước khi đọc chữ ở mọi thời điểm."
        )
        self.box.addWidget(self.mask_note)
        m.player.view.changed.connect(self.mask_status)
        self.box.addWidget(btn("Thử đọc khung hiện tại", self.test, True))
        self.result = label("Kết quả sẽ hiển thị ở đây.")
        self.box.addWidget(self.result)
        self.box.addStretch()

    def toggle_mask(self):
        view = self.m.player.view
        if not self.m.video or len(view.masks) >= 20:
            self.mark.setChecked(False)
            self.m.info(
                "Chọn video trước." if not self.m.video else "Tối đa 20 vùng che."
            )
            return
        self.m.player.pause()
        view.marking = self.mark.isChecked()
        view.pending = None
        self.mask_status()
        view.update()

    def mask_status(self):
        view = self.m.player.view
        n = len(view.masks)
        self.mark.setChecked(view.marking)
        self.mark.setText("Hủy khoanh" if view.marking else "Khoanh watermark")
        self.undo_mask.setEnabled(n > 0)
        self.clear_masks.setEnabled(n > 0)
        self.mask_note.setText(
            "Kéo chuột quanh link hoặc logo trên video. Tránh chữ thoại."
            if view.marking
            else f"{n} vùng cam cố định • OCR bỏ qua các vùng này. Khoanh thêm nếu có nhiều logo."
        )
        if hasattr(self.m, "output"):
            self.m.output.delogo.setEnabled(n > 0)
            if not n:
                self.m.output.delogo.setChecked(False)
            self.m.output.mask_info.setText(
                f"{n} vùng cam • Làm mờ có thể ảnh hưởng cả chữ hoặc hình bên dưới."
                if n
                else "Khoanh watermark trong tab Video để dùng tùy chọn này."
            )

    def remove_mask(self, all_regions):
        view = self.m.player.view
        view.marking = False
        view.pending = None
        if all_regions:
            view.masks.clear()
        elif view.masks:
            view.masks.pop()
        view.update()
        view.changed.emit()

    def selected_roi(self):
        if self.m.player.view.marking:
            raise ValueError("Kéo quanh watermark hoặc bấm Hủy khoanh trước khi đọc.")
        view = self.m.player.view
        if not view.confirmed or tuple(view.roi) == (0, 0, 1, 1):
            raise ValueError(
                "Hãy kéo khung xanh quanh phụ đề hoặc chọn một vùng có sẵn. Không quét toàn hình."
            )
        return tuple(view.roi)

    def set_roi(self, coords, confirmed=True):
        self.m.player.view.marking = False
        self.m.player.view.pending = None
        self.m.player.view.confirmed = confirmed
        self.m.player.view.roi = coords
        self.m.player.view.update()
        self.m.player.view.changed.emit()

    def auto(self):
        self.m.ocr.analyze()

    def test(self, output=None):
        m = self.m
        v = m.require()
        at = m.now()
        span = m.ocr.read_span()
        if span and not span[0] <= at < span[1]:
            at = span[0]
            m.player.scrub(round(at * 1000))
        roi = self.selected_roi()
        backend = m.ocr.engine.currentText()
        threshold = m.ocr.conf.value()

        def action(job):
            with stream(
                v,
                roi,
                1,
                at if span else min(at, max(0, v["duration"] - 0.1)),
                job,
                1,
                stop=span[1] if span else None,
            ) as frames:
                img = next(frames, None)
                if img is None:
                    raise ValueError("Không có khung hình trong khoảng đã chọn.")
                res = OCR(backend).read(img, (0, 0, 1, 1), threshold)
                if img is not None and hasattr(job, "preview"):
                    job.preview(img, at, res[0])
                return res

        m.run(
            action,
            lambda res: (self.result if output is None else output).setText(
                f"{res[1]:.0%}   {res[0] or 'Không thấy chữ'}"
            ),
        )
