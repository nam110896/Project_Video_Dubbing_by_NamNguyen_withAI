from PySide6.QtWidgets import QDialog
from .widgets import *
from core.gpt_review import MODEL, clipboard, imported


class KeyWorker(QThread):
    def __init__(self, key):
        super().__init__()
        self.key = key
        self.message = "Không kiểm tra được khóa."

    def run(self):
        from core.gpt_review import check_api

        try:
            self.message = check_api(self.key)
        except ValueError as exc:
            self.message = str(exc)
        except Exception:
            self.message = "Không kết nối được. Hãy kiểm tra mạng và thử lại."
        finally:
            self.key = ""


class GPTDialog(QDialog):
    def __init__(self, parent, rows, names):
        super().__init__(parent)
        self.rows, self.names = rows, names
        self.groups = None
        self.setWindowTitle("Duyệt bằng GPT • Video Dubber 2.2.8")
        self.resize(630, 485)
        box = QVBoxLayout(self)
        title(
            box, f"Kiểm tra {len(rows)} dòng phụ đề" if rows else "Kiểm tra khóa OpenAI"
        )
        self.worker = None
        self.tabs = QTabWidget()
        box.addWidget(self.tabs)
        api = QWidget()
        form = QVBoxLayout(api)
        self.tabs.addTab(api, "OpenAI API")
        form.addWidget(
            label(
                f"{MODEL} • Duyệt tự động theo ngữ cảnh. API tính phí riêng với ChatGPT Plus. Khóa chỉ dùng trong lần duyệt này."
            )
        )
        self.key = QLineEdit()
        self.key.setEchoMode(QLineEdit.Password)
        self.key.setPlaceholderText("Dán khóa OpenAI API vào đây")
        self.test_button = btn("Test API GPT", self.check_key)
        row(form, self.key, self.test_button)
        self.test_result = label(
            "Test gửi một yêu cầu ngắn có thể tính phí, không gửi phụ đề."
        )
        form.addWidget(self.test_result)
        row(form,
            btn("Mở Billing", lambda: QDesktopServices.openUrl(QUrl("https://platform.openai.com/settings/organization/billing/overview"))),
            btn("Mở Limits", lambda: QDesktopServices.openUrl(QUrl("https://platform.openai.com/settings/organization/limits"))),
        )
        self.key.textChanged.connect(
            lambda *_: self.test_result.setText(
                "Test chỉ gửi một câu thử, có thể tính phí."
            )
        )
        self.images = QCheckBox("Gửi thêm ảnh vùng chữ ở giữa mỗi dòng")
        form.addWidget(self.images)
        self.notice = label("")
        form.addWidget(self.notice)
        self.images.toggled.connect(self.describe)
        self.describe()
        form.addStretch()
        if not rows:
            self.images.hide()
            self.notice.hide()
            form.addWidget(btn("Đóng", self.reject))
            return
        row(
            form,
            btn("Hủy", self.reject),
            btn("Xác nhận gửi và duyệt", self.request, True),
        )
        manual = QWidget()
        layout = QVBoxLayout(manual)
        self.tabs.addTab(manual, "ChatGPT • Không cần khóa API")
        layout.addWidget(
            label(
                "1. Sao chép yêu cầu kèm lời thoại rồi dán vào ChatGPT.\n2. Sao chép toàn bộ câu trả lời và dán vào ô dưới. Nếu đã có tệp JSON đã duyệt, chọn Mở JSON."
            )
        )
        self.hint = label("Ứng dụng không tự gửi dữ liệu trong thẻ này.")
        row(
            layout,
            btn("Sao chép yêu cầu", self.copy_prompt),
            btn("Mở JSON", self.load_file),
        )
        layout.addWidget(self.hint)
        self.paste = QPlainTextEdit()
        self.paste.setPlaceholderText("Dán kết quả ChatGPT tại đây")
        layout.addWidget(self.paste)
        row(layout, btn("Hủy", self.reject), btn("Xem đề xuất", self.read_answer, True))

    def check_key(self):
        key = self.key.text().strip()
        if not key or not key.isascii() or not key.isprintable() or " " in key:
            self.test_result.setText("Nhập khóa OpenAI API trước khi thử.")
            return
        self.tabs.setEnabled(False)
        self.test_result.setText("Đang kiểm tra quyền gọi mô hình…")
        self.worker = KeyWorker(key)
        self.worker.finished.connect(self.checked)
        self.worker.start()

    def checked(self):
        worker, self.worker = self.worker, None
        self.tabs.setEnabled(True)
        self.test_result.setText(worker.message)
        worker.deleteLater()

    def reject(self):
        if self.worker is None:
            super().reject()

    def closeEvent(self, event):
        if self.worker is not None:
            event.ignore()
        else:
            super().closeEvent(event)

    def describe(self, *args):
        images = self.images.isChecked()
        step = 16 if images else 32
        count = (len(self.rows) + step - 1) // step
        extra = (
            f" Gửi thêm {len(self.rows)} ảnh cắt theo vùng đã chọn. Hãy kiểm tra vùng chữ trước khi gửi. Ảnh có thể làm tăng chi phí."
            if images
            else " Không gửi ảnh."
        )
        self.notice.setText(
            f"OpenAI sẽ nhận lời thoại, mốc thời gian, vai và danh sách tên riêng trong {count} lượt gọi API.{extra} Không gửi tệp video hoặc âm thanh. Hủy không hoàn lại phí của các lượt đã gửi."
        )

    def request(self):
        token = self.key.text().strip()
        if not token or not token.isascii() or not token.isprintable() or " " in token:
            QMessageBox.warning(
                self,
                "Kiểm tra khóa",
                "Nhập khóa API hợp lệ hoặc chọn thẻ ChatGPT không cần khóa.",
            )
            return
        self.accept()

    def copy_prompt(self):
        QApplication.clipboard().setText(clipboard(self.rows, self.names))
        self.hint.setText("Đã sao chép yêu cầu. Dán vào ChatGPT để kiểm tra.")

    def load_file(self):
        p = QFileDialog.getOpenFileName(
            self, "Mở kết quả GPT", "", "JSON (*.json *.txt)"
        )[0]
        if p:
            try:
                self.paste.setPlainText(Path(p).read_text("utf-8-sig"))
            except (OSError, UnicodeError):
                QMessageBox.warning(
                    self, "Đọc tệp", "Không đọc được kết quả. Chọn tệp JSON UTF-8."
                )
                return
            self.read_answer()

    def read_answer(self):
        try:
            self.groups = imported(self.rows, self.paste.toPlainText())
        except ValueError as e:
            QMessageBox.warning(self, "Kiểm tra kết quả", str(e))
            return
        self.accept()
