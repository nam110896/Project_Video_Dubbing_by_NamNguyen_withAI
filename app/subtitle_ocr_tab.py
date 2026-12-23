from core.ocr_engine import FOREIGN
from core import offline_nmt as nmt, builtin_qwen as q
from core.chinese import LANGS
from core.precision import DEEP
from .widgets import *
from PySide6.QtGui import QPixmap
from core.subtitle_detector import scan
from core.subtitle_manager import stamp
from core.adaptive import AUTO, PRESETS, analyze, extract
from PySide6.QtCore import QSettings


SLOW = {f"1 lần / {i} giây": 1 / i for i in (1, 2, 3, 5)}


def frequency(label):
    return SLOW[label] if label in SLOW else int(label)


class Ocr(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "02   Vùng chữ và tốc độ quét")
        self.settings = QSettings("VietDubPro", "SubtitleReader")
        self.intro = QLineEdit()
        self.outro = QLineEdit()
        self.intro.setPlaceholderText("00:01:30")
        self.outro.setPlaceholderText("00:01:45")
        self.range_note = label("")
        row(
            self.box,
            label("Bỏ đầu phim"),
            self.intro,
            label("Bỏ cuối phim"),
            self.outro,
        )
        self.box.addWidget(self.range_note)
        for field in [self.intro, self.outro]:
            field.setToolTip(
                "Thời lượng bỏ qua • phút:giây:mili giây • Để trống để không bỏ qua"
            )
            field.textChanged.connect(self.describe_range)
        self.describe_range()
        self.noise = QCheckBox(
            "Lọc thêm link và chữ rác • Dòng trên 60% ký hiệu lạ luôn được lọc"
        )
        self.noise.setChecked(self.settings.value("noise", True, type=bool))
        self.noise.toggled.connect(lambda b: self.settings.setValue("noise", b))
        self.box.addWidget(self.noise)
        self.tracks = QComboBox()
        self.take = btn("Lấy phụ đề có sẵn", self.extract_track, True)
        row(self.box, self.tracks, self.take)
        self.tracks.hide()
        self.take.hide()
        self.zone = label("")
        self.box.addWidget(self.zone)
        row(
            self.box,
            btn("Phân tích vùng", self.analyze, True),
            btn("Kéo chọn", self.select),
            *[
                btn(k, lambda box=box: m.importer.set_roi(box))
                for k, box in PRESETS.items()
            ],
        )
        m.player.view.changed.connect(self.describe)
        self.describe()
        self.crop = QLabel()
        self.crop.setFixedHeight(75)
        self.crop.setAlignment(Qt.AlignCenter)
        self.crop.setStyleSheet("background:#080d17; border-radius:6px;")
        self.crop.setText("Hình vùng chữ sẽ hiện ở đây khi quét")
        self.box.addWidget(self.crop)
        self.result = label(
            "Kéo chuột trên video để khoanh sát chữ, chừa đủ dấu và cả hai dòng."
        )
        row(self.box, btn("Thử đọc", lambda: m.importer.test(self.result)), self.result)
        self.engine = combo([DEEP, AUTO, "Việt HD", "PaddleOCR", "Tesseract", *FOREIGN])
        self.language_translator = combo([nmt.NAME, q.NAME])
        self.language_translator.setToolTip("Process Language: NMT nhanh miễn phí offline hoặc Qwen AI cục bộ.")
        self.fps = combo(["2", "5", "10", *SLOW])
        self.fps.setCurrentText("2")
        self.fps.setToolTip("Áp dụng cho Quét phụ đề và Auto Process. 2, 5, 10 là số lần quét trong một giây.")
        self.manual_rate = False
        self.fps.activated.connect(self.remember_rate)
        self.conf = number(0, 1, 0.8)
        self.conf.valueChanged.connect(lambda *_: m.editor.color())
        self.form(
            ("Language / OCR cục bộ", self.engine),
            ("Dịch khi Process Language", self.language_translator),
            ("Tần suất quét • cả Auto Process", self.fps),
            ("Ngưỡng duyệt", self.conf),
        )
        self.tip = label("")
        self.box.addWidget(self.tip)
        self.fps.currentIndexChanged.connect(self.update_tip)
        self.engine.currentIndexChanged.connect(self.update_tip)
        self.update_tip()
        self.merge = QCheckBox(
            "Gộp câu tương tự trên 70% cùng vai và bỏ chữ lặp liên tiếp"
        )
        self.merge.setChecked(True)
        self.box.addWidget(self.merge)
        self.auto_review = combo(
            [
                "Sau quét • Xem bảng",
                "Mở AI miễn phí • Qwen3 sau khi quét",
                "Mở GPT sau khi quét",
            ]
        )
        self.box.addWidget(self.auto_review)
        self.before_zh = None
        self.last_language = self.engine.currentText()
        self.restore_ocr = btn("Khôi phục trước khi chọn tiếng Trung", self.restore_before_chinese)
        self.restore_ocr.setEnabled(False)
        self.restore_ocr.setToolTip("Trả lại OCR, tần suất và vùng chữ trước khi chọn tiếng Trung. Giữ nguyên bảng phụ đề.")
        self.engine.currentTextChanged.connect(self.language_changed)
        row(
            self.box,
            btn("Quét phụ đề + Thanh lọc", lambda: self.go(False), True),
            btn("Tiếp tục bản quét", lambda: self.go(True)),
            btn("Lọc bảng đã quét", self.filter_old),
        )
        # Language selection is centralized in the dropdown above.
        self.restore_ocr.hide()
        self.auto_mp4 = btn("Auto Process → MP4", m.auto_process, True)
        self.auto_note = label("")
        self.fps.currentTextChanged.connect(self.show_rate)
        self.show_rate()
        row(self.box, self.auto_mp4, self.auto_note)
        self.auto_mp4.setToolTip(
            "Quét vùng chữ đã chọn. Dùng cấu hình của tab Trộn âm."
        )
        self.device = label("Đã bật xử lý cục bộ")
        row(self.box, btn("Thiết bị AI", self.hardware), self.device)
        self.box.addStretch()

    def chinese(self, lang):
        self.m.require()
        self.engine.setCurrentText(lang)
        if not self.manual_rate:
            self.fps.setCurrentText("5")
        self.m.importer.set_roi((0.05, 0.85, 0.95, 0.995))
        self.result.setText(
            "Đã chọn vùng chữ dưới. Có thể kéo lại khung xanh rồi bấm Thử đọc."
        )

    def restore_before_chinese(self):
        self.m.require()
        if self.before_zh is None:
            return
        engine, rate, manual, region, confirmed = self.before_zh
        self.engine.setCurrentText(engine)
        self.fps.setCurrentText(rate)
        self.manual_rate = manual
        self.m.importer.set_roi(region, confirmed)
        self.crop.setText("Bấm Thử đọc để kiểm tra vùng vừa khôi phục.")
        self.result.setText(f"Đã khôi phục {engine} • {self.rate_label()}" +
                            ("" if confirmed else " • Chọn vùng chữ trước khi quét."))

    def language_changed(self, name):
        if name in FOREIGN and self.last_language not in FOREIGN:
            view = self.m.player.view
            self.before_zh = (self.last_language, self.fps.currentText(),
                              self.manual_rate, tuple(view.roi), view.confirmed)
        elif name not in FOREIGN:
            self.before_zh = None
        self.last_language = name
        self.restore_ocr.setEnabled(self.before_zh is not None)
        foreign = name in FOREIGN
        self.auto_review.setVisible(not foreign)
        self.merge.setVisible(not foreign)
        self.noise.setVisible(name not in LANGS)
        if hasattr(self, "auto_mp4"):
            self.auto_mp4.setText(
                "PROCESS LANGUAGE → Việt → MP4"
                if foreign
                else "Auto Process → MP4"
            )
            self.show_rate()

    def remember_rate(self, *args):
        self.manual_rate = True

    def rate_label(self):
        choice = self.fps.currentText()
        return choice if choice in SLOW else f"{choice} lần/giây"

    def show_rate(self, *args):
        foreign=self.engine.currentText() in FOREIGN
        action="PROCESS LANGUAGE → Việt" if foreign else "Auto Process"
        enabled=not hasattr(self.m,"options") or self.m.options.checks["render"].isChecked()
        quick=hasattr(self.m,"output") and self.m.output.mp4_mode.currentIndex()==1
        if enabled:
            target="MP4 Nhanh" if quick else "MP4 Bình thường"
            detail=f"Âm gốc {self.m.output.quick_original_pct.value()}% + giọng lồng 100%" if quick else "Dùng thông số trong Trộn âm"
        else:
            target="Biên tập"
            detail="Đã tắt tạo giọng và xuất MP4 trong Cài đặt"
        if hasattr(self.m,"page30") and not foreign:
            action=self.m.d.tr3("Chạy theo Cài đặt","Run with Settings")
        self.auto_mp4.setText(action+" → "+target)
        self.auto_note.setText(f"{self.rate_label()} • {detail}")
        self.auto_mp4.setToolTip(detail)

    def read_span(self):
        from core.reading_range import bounds

        if not self.intro.text().strip() and not self.outro.text().strip():
            return None
        return bounds(
            self.m.require()["duration"], self.intro.text(), self.outro.text()
        )

    def describe_range(self, *args):
        try:
            span = self.read_span() if self.m.video else None
            note = (
                f"Đọc từ {stamp(span[0])} đến {stamp(span[1])} • {stamp(span[1] - span[0])}"
                if span
                else "Phút:giây:mili giây • Để trống để đọc toàn bộ phim"
            )
        except ValueError as e:
            note = str(e)
        self.range_note.setText(note)

    def reset_video(self, v):
        self.before_zh = None
        self.restore_ocr.setEnabled(False)
        self.manual_rate = False
        self.intro.clear()
        self.outro.clear()
        self.describe_range()
        self.tracks.clear()
        tracks = v.get("tracks", [])
        for t in sorted(
            tracks,
            key=lambda t: t["language"].lower() not in ("vie", "vi", "vietnamese"),
        ):
            self.tracks.addItem(
                f"#{t['index']} • {t['language']} • {t['codec']}   {t['title'][:24]}",
                t["index"],
            )
        self.tracks.setVisible(bool(tracks))
        self.take.setVisible(bool(tracks))
        self.engine.setCurrentText(DEEP)
        self.fps.setCurrentText("2")
        self.m.importer.result.setText(
            f"Có {len(tracks)} phụ đề văn bản. Vào Đọc chữ → Lấy phụ đề có sẵn để bỏ qua OCR."
            if tracks
            else "Mặc định quét 25% dưới khung hình. Kéo chọn để đổi vùng."
        )
        if tracks:
            self.result.setText(
                "Hãy chọn đúng ngôn ngữ. Sau khi lấy phụ đề, chọn Biên tập → Dịch sang Việt."
            )

    def extract_track(self):
        m = self.m
        v = m.require()
        span = self.read_span()
        idx = self.tracks.currentData()
        if m.editor.table.rowCount() and not m.restarting and not m.ask(
            "Thay bảng hiện tại bằng phụ đề có sẵn?"
        ):
            return

        def done(rows):
            m.editor.import_rows(rows)
            lang = next(
                (t["language"].lower() for t in v["tracks"] if t["index"] == idx), ""
            )
            hint = {
                "eng": "Anh",
                "en": "Anh",
                "ja": "Nhật",
                "jpn": "Nhật",
                "kor": "Hàn",
                "ko": "Hàn",
                "zh-tw": "Trung phồn thể",
                "zh-cn": "Trung giản thể",
                "zho": "Tự nhận diện",
                "chi": "Tự nhận diện",
                "zh": "Tự nhận diện",
            }.get(lang)
            if hint:
                QTimer.singleShot(0, lambda: m.editor.translate(hint))

        from core.reading_range import clip_rows

        m.run(
            lambda j: (
                clip_rows(extract(v, idx, j), span) if span else extract(v, idx, j)
            ),
            done,stage="extract",args=dict(idx=idx),
        )

    def analyze(self):
        m = self.m
        v = m.require()
        m.player.pause()
        selection = m.importer.selected_roi()

        def done(info):
            m.tabs.setCurrentIndex(1)
            if info is None:
                msg = "Không đủ mẫu chữ. Hãy dừng ở cảnh có phụ đề rồi kéo chọn vùng, hoặc điều chỉnh khung xanh."
            else:
                roi, speed, n, total, example = info

                self.fps.setCurrentText("1 lần / 1 giây" if speed == 1 else str(speed))
                msg = f"Phát hiện vùng chữ trong {n}/{total} mẫu • {speed} mẫu/giây. "
                if example:
                    t, text, _ = example
                    m.player.scrub(round(t * 1000))
                    msg += f"{stamp(t)}  {text[:88]}"
                else:
                    msg += "Kiểm tra lại bằng Thử đọc."
            self.result.setText(msg)
            m.importer.result.setText(msg)

        span = self.read_span()
        m.run(lambda j: analyze(v, j, selection, span), done,stage="analyze")

    def select(self):
        self.m.require()
        self.m.player.pause()
        self.m.player.request_frame()
        self.zone.setText(
            "Kéo từ góc trên trái đến góc dưới phải của phần phụ đề trên video bên trái."
        )

    def describe(self):
        x, y, r, b = self.m.player.view.roi
        self.zone.setText(
            "Mặc định • 25% dưới khung hình • Có thể kéo để đổi vùng."
            if not self.m.player.view.confirmed
            else f"Vùng đang chọn • rộng {r - x:.0%} × cao {b - y:.0%} • quét {(r - x) * (b - y):.1%} diện tích hình"
        )
        if hasattr(self, "crop"):
            self.crop.setText("Vùng mới • bấm Thử đọc để kiểm tra")
            self.result.setText("Chỉ phần trong khung xanh được đọc.")

    def update_tip(self, *args):
        self.tip.setText(
            f"{self.fps.currentText()} • Dễ sót lời thoại ngắn. Chỉ dùng khi chữ đứng lâu."
            if self.fps.currentText() in SLOW
            else {
                **{
                    k: "Khoanh sát chữ. Sau khi quét, chọn Dịch sang Việt trong Biên tập."
                    for k in FOREIGN
                },
                "Việt tự động": "Tự thử độ tương phản và màu chữ. Chỉ đọc trong vùng xanh.",
                DEEP: "Tự tách 1–3 dòng từ trên xuống. Đối chiếu câu khó ở tối đa 3 khung hình.",
                "Việt HD": "Ưu tiên chữ sáng có viền tối. Kéo chọn đủ cả hai dòng và dấu.",
                "PaddleOCR": "Tìm từng dòng trong vùng chọn. Thu hẹp vùng nếu video có logo.",
                "Tesseract": "Đọc cả vùng. Kéo chọn sát phần chữ trên nền đơn giản.",
            }[self.engine.currentText()]
            + "  "
            + {
                "1": "Chữ đứng lâu.",
                "2": "Thoại thông thường.",
                "5": "Thoại nhanh.",
                "10": "Chữ đổi rất nhanh, quét lâu hơn.",
            }[self.fps.currentText()]
        )

    def show_crop(self, img, t, text):
        h, w = img.shape[:2]
        q = QImage(img.data, w, h, img.strides[0], QImage.Format_BGR888).copy()
        self.crop.setPixmap(
            QPixmap.fromImage(q).scaled(
                max(80, self.crop.width() - 10),
                70,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            )
        )
        self.result.setText(stamp(t) + "   " + (text[:100] or "Không thấy chữ"))

    def filter_old(self):
        m = self.m
        m.editor.remove_noise()

    def hardware(self):
        from config.settings import providers

        self.device.setText(", ".join(providers()))

    def go(self, resume):
        m = self.m
        v = m.require()
        if m.editor.table.rowCount() and not m.restarting and not m.ask(
            "Thay bảng hiện tại bằng kết quả OCR?"
        ):
            return
        span = self.read_span()
        rate = frequency(self.fps.currentText())
        enabled = self.noise.isChecked()
        opts = (
            v,
            m.importer.selected_roi(),
            self.engine.currentText(),
            rate,
            self.conf.value(),
        )
        merge = self.merge.isChecked()

        def done(pair):
            result, raw = pair
            m.show_rows(result)
            if not m.workspace.flush(True):
                raise ValueError(m.status.text())
            if raw != result:
                m.editor.snapshot = raw
                m.editor.undo_button.setEnabled(True)
                m.status.setText(
                    f"{len(raw)} → {len(result)} dòng • Hoàn tác để xem bản chưa lọc"
                )

            if opts[2] in FOREIGN:
                m.editor.receipt.setText(
                    f"Đã đọc {len(result)} dòng • {opts[2]} • Xuất SRT để giữ nguyên ngoại ngữ hoặc chọn Dịch sang Việt."
                )
            elif not getattr(m,"background30",False) and self.auto_review.currentIndex() == 1:
                QTimer.singleShot(0, m.editor.local_ai)
            elif not getattr(m,"background30",False) and self.auto_review.currentIndex() == 2:
                QTimer.singleShot(0, m.editor.gpt)

        from core import cleaning302
        cleaning=cleaning302.policy(m)
        home=m.workspace.home

        def run_scan(j):
            from core.finishing import filter_dialogue
            first = cleaning302.frame_filter(cleaning,opts[2],merge,enabled,j,home)
            result, raw = scan(
                *opts,
                j,
                resume,
                dedupe=merge,
                keep_raw=True,
                filter_noise=enabled,
                span=span,
                safe_clean=cleaning is not None, before_frames=first,
            )
            j.check()
            if first is not None:
                return result, raw
            if cleaning is not None:
                cfg=cleaning if opts[2] not in FOREIGN else dict(cleaning,mode="safe",pack=dict(cleaning["pack"],rules=[],custom=[]))
                decisions=cleaning302.analyze(result,cfg,merge=merge,noise=enabled,job=j,continuous_ocr=True)
                cleaning302.report(home,"ocr",decisions,cleaning)
                result=cleaning302.result(decisions)
            elif opts[2] not in FOREIGN:
                filtered = [b for _,b in filter_dialogue(result,merge=merge) if b]
                result = sorted(filtered,key=lambda r:r["start"]) or result
            j.check()
            return result, raw

        m.run(run_scan,done,stage="ocr",args={"cleaning302":cleaning} if cleaning is not None else {})
