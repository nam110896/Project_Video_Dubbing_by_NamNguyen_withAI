from PySide6.QtCore import QThread, Signal, QUrl, QLockFile
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QProgressBar, QFileDialog
from .widgets import btn, label
from core import english312 as voice
from core.book27 import safe_dir
from config.settings import DATA
from pathlib import Path


class Installer(QThread):
    progress = Signal(int)

    def run(self):
        self.error = None
        try:
            folder = safe_dir(DATA, 'English')
            lock = QLockFile(str(folder/'.install.lock'))
            if not lock.tryLock(0):
                raise ValueError('Piper • Busy')
            try:
                voice.install(folder, self.progress.emit, self.isInterruptionRequested, self.source)
            finally:
                lock.unlock()
        except voice.Cancelled:
            self.error = ''
        except Exception as exc:
            self.error = type(exc).__name__+' • '+str(exc).split('?')[0][:180]


class EnglishVoice(QDialog):
    def __init__(self, owner):
        super().__init__(owner)
        en = getattr(getattr(owner.m,'appearance',None),'en',False)
        self.t = t = lambda vi,eng: eng if en else vi
        self.setWindowTitle(t('Cài giọng Anh','Install English voice'))
        self.setMinimumWidth(490)
        layout = QVBoxLayout(self)
        layout.addWidget(label('Piper   /   English (US)   •   Lessac Medium   •   63 MB'))
        layout.addWidget(label(t('Tải một lần từ Hugging Face. Sau đó dùng offline cho video và sách.',
                                 'Download once from Hugging Face. Works offline for video and books.')))
        self.note = label(t('Sẵn sàng tải','Ready to download'))
        if all((DATA/'English'/n).is_file() for n in voice.FILES):
            self.note.setText(t('Đã có tệp giọng. Chỉ cài lại nếu cần sửa lỗi.','Voice files found. Reinstall only for repairs.'))
        layout.addWidget(self.note)
        self.bar = QProgressBar()
        self.bar.setValue(0)
        layout.addWidget(self.bar)
        self.auto = btn(t('Tải và cài tự động','Download and install'),self.begin,True)
        layout.addWidget(self.auto)
        self.helpbox = QDialog(self)
        self.helpbox.setWindowTitle(t('Cài từ máy','Install from disk'))
        help_layout = QVBoxLayout(self.helpbox)
        help_layout.addWidget(label(t('1. Nhấn lần lượt hai nút bên dưới. Lưu cả hai tệp vào cùng một thư mục, giữ nguyên tên.',
                                     '1. Click both buttons below. Save both files in the same folder with their original names.')))
        for name in voice.FILES:
            help_layout.addWidget(btn(name,lambda n=name: QDesktopServices.openUrl(QUrl(voice.BASE+n+'?download=true'))))
        help_layout.addWidget(label(t('2. Chọn tệp .onnx. App tự tìm .onnx.json, kiểm tra và cài giọng.',
                                     '2. Select the .onnx file. The app finds its .onnx.json, checks and installs the voice.')))
        help_layout.addWidget(btn(t('Chọn tệp .onnx','Select .onnx file'),self.manual,True))
        buttons = QHBoxLayout()
        layout.addLayout(buttons)
        self.helpbtn = btn(t('Hướng dẫn và cài từ máy','Help and manual installation'),self.helpbox.exec)
        self.cancel = btn(t('Đóng','Close'),self.reject)
        buttons.addWidget(self.helpbtn)
        buttons.addWidget(self.cancel)
        self.worker = None

    def manual(self):
        path,_ = QFileDialog.getOpenFileName(self.helpbox,voice.MODEL,'',f'Piper ({voice.MODEL})')
        if path:
            self.helpbox.accept()
            self.begin(Path(path).parent)

    def begin(self, source=None):
        self.auto.setEnabled(False)
        self.helpbtn.setEnabled(False)
        self.cancel.setText(self.t('Hủy','Cancel'))
        self.bar.setValue(0)
        self.note.setText(self.t('Đang chuẩn bị giọng…','Preparing voice…'))
        self.worker = Installer(self)
        self.worker.source = source
        self.worker.progress.connect(self.update_bar)
        self.worker.finished.connect(self.done_install)
        self.worker.start()

    def update_bar(self, pct):
        self.bar.setValue(pct)
        if pct==98:
            self.note.setText(self.t('Đang thử tạo âm thanh…','Testing speech synthesis…'))

    def done_install(self):
        error = self.worker.error
        self.worker.deleteLater()
        self.worker = None
        if error is None:
            self.bar.setValue(100)
            self.accept()
            return
        self.auto.setEnabled(True)
        self.helpbtn.setEnabled(True)
        self.cancel.setText(self.t('Đóng','Close'))
        self.note.setText(self.t('Thử lại hoặc chọn Hướng dẫn và cài từ máy.','Retry or choose Help and manual installation.')+'\n'+error if error else self.t('Đã hủy','Cancelled'))

    def reject(self):
        if self.worker:
            self.worker.requestInterruption()
            self.note.setText(self.t('Đang dừng…','Stopping…'))
        else:
            super().reject()

    def closeEvent(self,event):
        if self.worker:
            event.ignore()
            self.reject()
        else:
            super().closeEvent(event)
