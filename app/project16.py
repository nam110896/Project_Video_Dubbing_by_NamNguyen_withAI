from PySide6.QtCore import QLockFile
from .widgets import btn, QFileDialog, QInputDialog, Path, folder, QWidget, QVBoxLayout, QLineEdit, row, title, label
from config.settings import DATA, digest, TITLE
from core import portable16 as pack, projects25
from core.export_names import safe_name
from core.video_reader import probe


def install(m):
    header = m.centralWidget().layout().itemAt(0).layout()
    m.pack_btn = btn("Tạo thư mục dự án", lambda: create(m))
    m.open_pack = btn("Mở thư mục dự án", lambda: choose(m), True)
    m.pack_btn.setToolTip(
        "Sao chép video và dữ liệu hiện có. Tự lưu các bước tiếp theo trong thư mục mới."
    )
    m.open_pack.setToolTip(
        "Mở dự án tự lưu trong Projects hoặc dự án từ máy khác."
    )
    header.insertWidget(3, m.pack_btn)
    header.insertWidget(4, m.open_pack)
    for i in range(2, 7):
        header.setStretch(i, 0)
    m.project_actions = [m.open_pack, m.pack_btn]
    m.project_lock = None
    m.workspace.portable = None
    # Visible controls in Settings. The old workspace panel is hidden.
    panel = QWidget()
    box = QVBoxLayout(panel)
    box.setContentsMargins(0, 0, 0, 0)
    title(box, "Dự án • Tự lưu")
    m.project_location = QLineEdit()
    m.project_location.setReadOnly(True)
    m.project_location.setPlaceholderText("Chưa mở dự án")
    box.addWidget(label("Thư mục đang xử lý"))
    box.addWidget(m.project_location)
    row(box, btn("Mở thư mục hiện tại", lambda: m.workspace.open_dir() if m.video else folder(projects25.directory(m.workspace.root))),
        btn("Danh sách thư mục", lambda: folder(projects25.directory(m.workspace.root))))
    row(box, m.workspace.known, btn("Mở dự án đã lưu", lambda: open_selected(m), True))
    row(box, btn("Tiếp tục phim gần nhất", lambda: open_recent(m)))
    box.addWidget(label("Tự lưu tại " + str(projects25.directory(m.workspace.root)) + ". Dự án cũ được chuyển sang đây khi mở lại. Video nguồn giữ nguyên."))
    m.options.box.insertWidget(1, panel)


def create(m, dest=None):
    if m.worker:
        return
    v = m.require()
    ws = m.workspace
    if dest is None:
        parent = QFileDialog.getExistingDirectory(m, "Chọn nơi lưu thư mục dự án", str(projects25.directory(ws.root)))
        if not parent:
            return
        default = "project-" + safe_name(Path(v["path"]).stem)[:64].rstrip(". ")
        if (Path(parent)/default).exists():
            default += "-portable"
        name, yes = QInputDialog.getText(
            m,
            "Tạo thư mục dự án",
            f"Tên thư mục mới trong {parent}\nSao chép video ({v['size']/1024**3:.2f} GB), dữ liệu và kết quả hiện có. Giữ nguyên bản gốc.",
            text=default,
        )
        if not yes:
            return
        if name != safe_name(name) or not name.strip():
            raise ValueError("Tên thư mục không hợp lệ.")
        dest = Path(parent) / name
    if not ws.flush(True):
        raise ValueError("Chưa lưu được dự án hiện tại.")
    args = (dest, v, ws.home, ws.voice_dir(), m.output.path.text(), ws.portable)

    def completed(root):
        m.load(root, created=True)

    m.run(lambda j: pack.create(*args, j), completed, preparation=True)


def choose(m):
    if m.worker:
        return
    root = QFileDialog.getExistingDirectory(m, "Chọn dự án video hoặc sách", str(projects25.directory(m.workspace.root)))
    if root:
        try:
            if (Path(root)/"book.json").is_file():
                m.book.open_project(Path(root))
                m.tabs.setCurrentIndex(m.book_index)
                return
            m.load(root)
        except (OSError, ValueError, KeyError, TypeError) as e:
            m.alert(e)


def open_selected(m):
    if m.worker:
        return
    path = m.workspace.known.currentData()
    if path:
        try:
            m.load(path)
        except (OSError, ValueError, KeyError, TypeError) as e:
            m.alert(e)


def open_recent(m):
    if m.worker:
        return
    try:
        m.workspace.resume()
    except (OSError, ValueError, KeyError, TypeError) as e:
        m.alert(e)


def prepare(m, root):
    if not root:
        return None
    if root == m.workspace.portable:
        return m.project_lock
    lock = QLockFile(str(DATA / ("portable-" + digest(str(root).casefold()) + ".lock")))
    if not lock.tryLock(0):
        raise ValueError("Dự án đang mở ở cửa sổ khác. Đóng cửa sổ đó trước.")
    return lock


def load_film(root, j):
    film, manifest, d = pack.validate(root, j)
    v = probe(film, j)
    v["key"] = manifest["key"]
    v["masks"] = d["video"].get("masks", [])
    return v


def display(m, root):
    m.setWindowTitle(TITLE + "  •  3.1.12" + ("  •  " + root.name if root else ""))
    m.workspace.portable = root
    m.project_location.setText(str(root) if root else "")
    m.output.path.setReadOnly(bool(root))
    m.options.folder_edit.setReadOnly(bool(root))
    if root:
        m.output.path.setText(str(root / pack.OUTPUT))
        m.output.last = root / pack.OUTPUT
        m.status.setText("Dự án đang tự lưu • " + str(root))


def local_inputs(m, paths, done):
    root = m.workspace.portable
    if not root or not paths:
        return done(paths)
    if all(
        any(
            Path(p).resolve().is_relative_to(root / k)
            for k in (pack.SOURCE, pack.OUTPUT)
        )
        for p in paths
    ):
        return done(paths)
    if not m.ask("Sao chép tệp bổ sung vào Media để có thể tiếp tục trên máy khác?"):
        return
    m.run(lambda j: [str(pack.import_media(root, p, j)) for p in paths], done, preparation=True)
