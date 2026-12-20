from .widgets import *
from PySide6.QtWidgets import QDialog
from .ai_manager import settings, locations, remember, refresh
from core import ai_storage as storage, builtin_qwen as q


def restore():
    cfg = settings()
    binary = cfg.value("Portable", "")
    storage.configure(
        Path(cfg.value("ModelFile", str(storage.DEFAULT))),
        Path(binary) if binary else None,
        cfg.value("PortableSHA", ""),
    )


def save_paths(paths):
    model, binary, sha = paths
    storage.configure(*paths)
    cfg = settings()
    cfg.setValue("ModelFile", str(model))
    cfg.setValue("Portable", str(binary) if binary else "")
    cfg.setValue("PortableSHA", sha)
    cfg.sync()
    if cfg.status() != cfg.Status.NoError:
        raise ValueError("Không lưu được đường dẫn. Hãy kiểm tra quyền của tài khoản.")


def open_setup(m, download=False, initial=0):
    if m.worker:
        return
    from PySide6.QtCore import QStandardPaths

    d = QDialog(m)
    title_text = "Tải AI" if download else "Cài AI"
    d.setWindowTitle(title_text)
    d.resize(650, 345)
    box = QVBoxLayout(d)
    title(box, "Tải gói về máy" if download else "Cài từ tệp trên máy")
    kind = combo(["Qwen3 4B tích hợp • 2,50 GB", "Ollama cho Dubber • ZIP 1,78 GB"])
    kind.setCurrentIndex(initial)
    box.addWidget(kind)
    cfg = settings()
    source = QLineEdit()
    target = QLineEdit()

    def add(field, text):
        field.setReadOnly(True)

        def pick():
            path = QFileDialog.getExistingDirectory(d, text, field.text())
            if path:
                field.setText(path)
                field.setCursorPosition(0)

        row(box, field, btn(text, pick))

    add(source, "Nơi lưu gói" if download else "Thư mục chứa gói")
    if not download:
        add(target, "Thư mục cài")
    info = label("")
    box.addWidget(info)
    force = QCheckBox("Tải lại dù đã có gói hợp lệ")
    if download:
        box.addWidget(force)

    def show(i):
        force.setChecked(False)
        default = QStandardPaths.writableLocation(
            QStandardPaths.DownloadLocation
        ) or str(Path.home() / "Downloads")
        source.setText(cfg.value(f"Package{i}", str(Path(default) / "DubberAI")))
        active = storage.exe if i else q.MODEL
        target.setText(str(active.parent.parent if active else q.DATA))
        filename = storage.ARCHIVE if i else q.FILE
        info.setText(
            filename
            + "\n"
            + (
                "Chỉ tải và kiểm tra tệp. Dùng nút Cài AI để cài sau."
                if download
                else "Cài ngoại tuyến từ thư mục đã chọn hoặc dùng lại tệp hợp lệ trên máy. "
                + (
                    "Cần thêm 2,42 GB để giải nén. Mô hình Ollama được tải riêng."
                    if i
                    else "Bản gốc được giữ lại."
                )
                + "\nĐang dùng • "
                + (str(active) if active else "Ollama hệ thống")
            )
        )

    kind.currentIndexChanged.connect(show)
    show(initial)
    if not download:
        box.addWidget(btn("Khôi phục đường dẫn mặc định", lambda: d.done(2)))
    row(box, btn("Đóng", d.reject), btn(title_text, d.accept, True))
    result = d.exec()
    i = kind.currentIndex()
    folder = Path(source.text())
    root = Path(target.text())
    redo = force.isChecked()
    d.deleteLater()
    if not result:
        return
    if result == 2:
        if m.ask("Trở về đường dẫn mặc định cho công cụ này và giữ nguyên các tệp?"):
            if not i:
                q.release()
            save_paths(
                (q.MODEL, None, "")
                if i
                else (storage.DEFAULT, storage.exe, storage.signature)
            )
        return
    if not folder.is_absolute() or (not download and not root.is_absolute()):
        return m.info("Cần chọn đường dẫn hợp lệ.")
    if download:

        def downloaded(path):
            settings().setValue(f"Package{i}", str(path.parent))
            m.info(
                f"Đã kiểm tra gói. Chưa cài đặt.\n{path}\nBấm Cài AI khi muốn sử dụng."
            )

        return m.run(lambda j: storage.download(folder, i, redo, j), downloaded)
    if (
        i
        and storage.exe
        and storage.exe.parent.parent == root
        and storage.exe.is_file()
    ):
        return refresh(m.editor, "qwen3:4b")
    dirs = [folder, *locations()]

    def done(paths):
        save_paths(paths)
        settings().setValue(f"Package{i}", str(folder))
        if i:
            m.info(
                f"Đã mở Ollama tại {root}. Chọn mô hình và nhấn Tải mô hình nếu cần."
            )
            refresh(m.editor, "qwen3:4b")
        else:
            remember(m.editor, q.NAME)
            m.info(f"Đã cài Qwen3 làm AI mặc định.\n{paths[0]}")

    m.run(lambda j: storage.install(root, i, False, dirs, j), done)
