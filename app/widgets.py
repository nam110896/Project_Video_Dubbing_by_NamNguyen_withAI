from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QDoubleSpinBox,
    QCheckBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QPlainTextEdit,
    QFileDialog,
    QMessageBox,
    QInputDialog,
    QProgressBar,
    QSlider,
    QMainWindow,
    QApplication,
    QScrollArea,
)
from PySide6.QtCore import Qt, QRect, QPoint, QUrl, QThread, Signal, QTimer
from PySide6.QtGui import QPainter, QColor, QPen, QDesktopServices, QIcon, QImage
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput, QVideoSink
from pathlib import Path


from core import local229 as store
class QFileDialog(QFileDialog):
    @staticmethod
    def getOpenFileName(*args,**kwargs):
        from PySide6.QtWidgets import QFileDialog as Dialog
        result=Dialog.getOpenFileName(*args,**kwargs)
        if result[0]:store.protect(result[0])
        return result
    @staticmethod
    def getOpenFileNames(*args,**kwargs):
        from PySide6.QtWidgets import QFileDialog as Dialog
        result=Dialog.getOpenFileNames(*args,**kwargs)
        store.protect(*result[0])
        return result

def row(layout, *widgets):
    group = QHBoxLayout()
    for w in widgets:
        group.addWidget(w)
    layout.addLayout(group)


def btn(text, func, primary=False):
    b = QPushButton(text)
    if primary:
        b.setObjectName("primary")
    b.clicked.connect(lambda checked=False: func())
    return b


def label(text):
    w = QLabel(text)
    w.setTextFormat(Qt.PlainText)
    w.setWordWrap(True)
    return w


def combo(items):
    c = QComboBox()
    c.addItems(items)
    return c


def number(lo, hi, value, step=0.05, precision=2):
    w = QDoubleSpinBox()
    w.setDecimals(precision)
    w.setRange(lo, hi)
    w.setSingleStep(step)
    w.setValue(value)
    return w


def title(box, s):
    l = label(s)
    l.setObjectName("head")
    box.addWidget(l)


def folder(path):
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))


class Page(QWidget):
    def __init__(self, main):
        super().__init__()
        self.m = main
        self.box = QVBoxLayout(self)
        self.box.setSpacing(10)

    def form(self, *pairs):
        f = QFormLayout()
        f.setRowWrapPolicy(QFormLayout.WrapLongRows)
        for name, field in pairs:
            f.addRow(name, field)
        self.box.addLayout(f)
