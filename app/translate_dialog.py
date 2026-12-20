from PySide6.QtWidgets import QDialog
from .widgets import *
from core.translate import LANG, GOOGLE, source_text, translate
from core.local_review import MODELS
from core.google_modes import FREE
from core.offline_nmt import NAME as NMT
from core.subtitle_manager import validate


def open_translation(editor, language=None):
    m = editor.m
    rows = editor.rows()
    validate(rows, m.require()["duration"])
    count = sum(len(source_text(r)) for r in rows)
    d = QDialog(editor)
    d.setWindowTitle("Dịch phụ đề sang tiếng Việt")
    d.resize(570, 305)
    box = QVBoxLayout(d)
    title(box, f"{len(rows)} dòng   •   {count:,} ký tự   →   Tiếng Việt")
    src = combo(list(LANG))
    if language in LANG:
        src.setCurrentText(language)
    from .ai_manager import default_index, remember

    provider = combo(
        [
            GOOGLE,
            "Ollama • Qwen3 4B",
            "Ollama • Qwen3 8B",
            MODELS[2],
            "Ollama • Qwen3 mặc định",
            NMT,
        ]
    )
    provider.setCurrentIndex(getattr(editor, "translation_index", default_index()))
    row(box, label("Tiếng gốc"), src, label("Dịch bằng"), provider)
    key = QLineEdit()
    key.setEchoMode(QLineEdit.Password)
    key.setPlaceholderText("Khóa Google Cloud Translation API • chỉ lần này")
    box.addWidget(key)
    note = label("")
    box.addWidget(note)
    help_btn = btn(
        "Hướng dẫn Google",
        lambda: QDesktopServices.openUrl(
            QUrl("https://cloud.google.com/translate/docs/setup")
        ),
    )
    box.addWidget(help_btn)

    def toggle(i):
        key.setVisible(i == 0)
        help_btn.setVisible(i == 0)
        note.setText(
            "Google nhận văn bản phụ đề khi bạn xác nhận. Cần bật thanh toán. Có thể mất phí nếu vượt hạn mức miễn phí. App không biết số dư hạn mức của bạn."
            if not i
            else "Dịch ngay trên máy, không mất phí API. Cài và tải đúng mô hình ở Biên tập → AI miễn phí trước khi dùng."
        )

    provider.currentIndexChanged.connect(toggle)
    toggle(provider.currentIndex())
    box.addWidget(
        label(
            "So sánh từng câu trước khi áp dụng. Giữ nguyên vai và mốc thời gian. Dòng Cần xem có thể còn chữ gốc hoặc thay đổi số."
        )
    )

    def accept():
        if provider.currentIndex() == 0:
            if not key.text().strip():
                m.info("Nhập khóa Google hoặc chọn Qwen3 tích hợp để dùng miễn phí.")
                return
            if not m.ask(
                f"Gửi {count:,} ký tự phụ đề đến Google Cloud Translation để dịch? Có thể phát sinh phí. Hủy giữa chừng vẫn có thể tính phí phần đã gửi."
            ):
                return
        d.accept()

    def open_lab():
        d.reject()
        if not m.lab.from_editor():
            return
        m.lab.language.setCurrentText(src.currentText())
        m.lab.google_mode(FREE)
        m.tabs.setCurrentIndex(6)

    box.addWidget(
        btn("Google Web miễn phí / So sánh trong AI Translation Lab", open_lab)
    )
    row(box, btn("Hủy", d.reject), btn("Dịch toàn bộ", accept, True))
    ok = d.exec()
    idx = editor.translation_index = provider.currentIndex()
    service = NMT if provider.currentText() == NMT else GOOGLE if not idx else MODELS[idx - 1]
    secret = key.text().strip() if not idx else ""
    language = src.currentText()
    key.clear()
    d.deleteLater()
    if ok:

        def translated(groups):
            if idx and service != NMT:
                remember(editor, service)
            editor.suggest(rows, groups, "Dịch • " + language + " → Việt • " + service)

        def work(job):
            if language == "Việt" and service in MODELS:
                from core.local_review import polish
                revised, _ = polish(rows, job, service)
                return [([r], b) for r, b in zip(rows, revised, strict=True)]
            return translate(rows, language, service, secret, job)

        m.run(work, translated,stage="translate",args=dict(language=language,idx=idx))
