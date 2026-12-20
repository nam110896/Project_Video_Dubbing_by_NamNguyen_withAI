from .widgets import *
from PySide6.QtCore import QSettings, QStandardPaths
from PySide6.QtWidgets import QDialog
from core import ai_inventory as inv, local_review as ai, builtin_qwen as q
from core.context_review import parse_names
from core.subtitle_manager import validate
import os, sys


def settings():
    return QSettings("VietDubPro", "AI")


def locations():
    cfg = settings()
    return [
        cfg.value("ExtraDir", ""),
        cfg.value("SetupDir", ""),
        str(Path(sys.executable).parent),
        str(q.ROOT),
        str(q.ROOT / "bin" / "qwen"),
        str(q.MODEL.parent),
        QStandardPaths.writableLocation(QStandardPaths.DownloadLocation),
        str(Path.home() / "Downloads"),
    ]


def remember(editor, model):
    settings().setValue("Preferred", model)
    editor.translation_index = ai.MODELS.index(model) + 1


def default_index():
    pref = settings().value("Preferred", "")
    if pref in ai.MODELS:
        return ai.MODELS.index(pref) + 1
    if not q.ready():
        found = inv.local_models()
        for i, m in enumerate(ai.MODELS, 1):
            if m in found:
                return i
    return ai.MODELS.index(q.NAME) + 1


def refresh(editor, chosen=None):
    dirs = locations()
    editor.m.run(
        lambda j: inv.discover(dirs, j), lambda info: manage(editor, info, chosen)
    )


def manage(editor, state, chosen=None):
    m = editor.m
    selected = inv.choose(state, settings().value("Preferred", ""))
    choices = [q.NAME, "qwen3:4b", "qwen3:8b"]
    if "qwen3:latest" in state["models"]:
        choices.append("qwen3:latest")
    if selected in inv.available(state):
        remember(editor, selected)
    d = QDialog(editor)
    d.setWindowTitle("AI miễn phí • Quản lý và sử dụng")
    d.resize(640, 395)
    box = QVBoxLayout(d)
    title(box, "AI trên máy")
    qs = (
        "Đã cài"
        if state["installed"]
        else (
            "Đã có tệp để cài"
            if state["gguf"]
            else "Tệp không hợp lệ" if state["invalid"] else "Chưa có mô hình"
        )
    )
    os_status = (
        "Đang chạy"
        if state["running"]
        else (
            "Đã cài • chưa mở"
            if state["exe"]
            else "Đã có bộ cài" if state["setup"] else "Chưa cài"
        )
    )
    box.addWidget(label(f"Qwen3 tích hợp   •   {qs}\nOllama   •   {os_status}"))
    models = combo(
        [q.NAME, "Ollama • Qwen3 4B", "Ollama • Qwen3 8B"]
        + (["Ollama • Qwen3 mặc định"] if len(choices) > 3 else [])
    )
    models.setCurrentIndex(choices.index(chosen if chosen in choices else selected))
    box.addWidget(models)
    note = label("")
    note.setTextInteractionFlags(Qt.TextSelectableByMouse)
    box.addWidget(note)
    row(
        box,
        btn("Tìm bộ cài", lambda: d.done(4)),
        btn("Tải AI", lambda: d.done(6)),
        btn("Cài AI", lambda: d.done(7)),
        btn("Kiểm tra lại", lambda: d.done(5)),
    )
    chosen_ids = set(editor.selected())
    modes = combo(
        ["Nhanh • Chỉ câu nghi lỗi, có thể bỏ sót lỗi nghĩa", "Đầy đủ • Mọi câu thoại"]
        + ([f"Chỉ {len(chosen_ids)} dòng đã chọn"] if chosen_ids else [])
    )
    modes.setCurrentIndex(settings().value("ReviewMode", 0, type=int))
    box.addWidget(modes)
    if editor.vietcheck.isChecked():
        box.addWidget(
            label(
                "VietCheck v3 đang bật • Chọn Đầy đủ để kiểm tra cả bảng. Chỉ xử lý trên máy."
            )
        )
    batch = combo(["50", "25", "12"])
    batch.setCurrentText(editor.batch.currentText())
    batch.currentTextChanged.connect(editor.batch.setCurrentText)
    row(box, label("Số dòng tối đa mỗi lượt • Tự chia nhỏ nếu cần"), batch)
    reuse = QCheckBox("Lưu và dùng lại kết quả trên máy cho nhóm câu không đổi")
    reuse.setChecked(True)

    def clear_saved():
        if m.ask(
            "Xóa các đề xuất AI đã lưu trên máy? Phụ đề trong bảng vẫn được giữ nguyên."
        ):
            for p in ai.CACHE.glob("*.json"):
                p.unlink(missing_ok=True)
            clear.setText("Đã xóa")

    clear = btn("Xóa bộ nhớ đệm", clear_saved)
    row(box, reuse, clear)
    action = btn("", lambda: d.done(2), True)
    review = btn("Bắt đầu duyệt", d.accept, True)
    row(box, btn("Đóng", d.reject), action, review)

    def describe(index):
        model = choices[index]
        ready = model in inv.available(state) and (model == q.NAME or state["running"])
        review.setEnabled(bool(ready and editor.table.rowCount()))
        if ready:
            caption = "Dùng mặc định"
            text = "Đã sẵn sàng • Dùng cho cả dịch và duyệt phụ đề. Không cần tải lại."
        elif model == q.NAME:
            caption = "Cài từ tệp" if state["gguf"] else "Tải Qwen3"
            text = (
                str(state["gguf"])
                if state["gguf"]
                else (
                    "Tệp cũ không đúng kích thước hoặc mã kiểm tra. "
                    if state["invalid"]
                    else ""
                )
                + "Chọn thư mục có "
                + q.FILE
                + " hoặc tải 2,5 GB một lần."
            )
        elif state["running"]:
            caption = "Tải mô hình"
            text = f"Ollama đã chạy nhưng thiếu {model}. Chỉ tải mô hình đã chọn."
        elif state["exe"]:
            caption = "Mở Ollama"
            text = str(state["exe"]) + "\nKhi Ollama mở xong, nhấn Kiểm tra lại."
        elif state["setup"]:
            caption = "Cài Ollama"
            text = (
                str(state["setup"])
                + "\nSau khi cài xong, mở Ollama và nhấn Kiểm tra lại."
            )
        else:
            caption = "Tải Ollama"
            text = "Tải gói ZIP cho Dubber rồi chọn Cài AI. Nếu có OllamaSetup.exe, chọn Tìm bộ cài."
        action.setText(caption)
        note.setText(text)

    models.currentIndexChanged.connect(describe)
    describe(models.currentIndex())
    result = d.exec()
    mode = modes.currentIndex()
    force = not reuse.isChecked()
    idx = models.currentIndex()
    model = choices[idx]
    d.deleteLater()
    if not result:
        return
    if result in (6, 7):
        from .ai_setup import open_setup

        return open_setup(m, result == 6, int(idx > 0))
    if result == 4:
        path = QFileDialog.getExistingDirectory(
            editor, "Chọn thư mục chứa bộ cài hoặc mô hình"
        )
        if path:
            settings().setValue("ExtraDir", path)
        return refresh(editor, model)
    if result == 5:
        return refresh(editor, model)
    if result == 1:
        remember(editor, model)
        revision = (
            state["models"].get(model) if isinstance(state["models"], dict) else None
        )
        return review_saved(editor, mode, model, chosen_ids, force, revision)

    def installed(msg):
        remember(editor, model)
        m.info(msg)

    if model == q.NAME:
        if state["gguf"]:
            return m.run(lambda j: inv.import_model(state["gguf"], j), installed)
        if state["installed"]:
            return installed("Đã chọn Qwen3 tích hợp cho dịch và duyệt.")
        from .ai_setup import open_setup

        return open_setup(m, True, 0)
    if state["running"]:
        if model in state["models"]:
            return m.run(lambda j: ai.check(model, j), installed)
        return m.run(lambda j: ai.download(model, j), installed)
    if inv.storage.exe:
        return m.run(lambda j: inv.storage.ensure(j), lambda _: refresh(editor, model))
    file = state["exe"] or state["setup"]
    if not file:
        from .ai_setup import open_setup

        return open_setup(m, True, 1)
    elif m.ask(f"Mở tệp này? Chỉ tiếp tục nếu bạn nhận ra nguồn tải.\n{file}"):
        if file.name.lower() == "ollama.exe":
            import subprocess

            subprocess.Popen(
                [str(file), "serve"],
                cwd=file.parent,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        elif os.name == "nt":
            try:
                os.startfile(
                    str(file.resolve()), "open", cwd=str(file.resolve().parent)
                )
            except OSError:
                m.info("Windows chưa mở được tệp. Hãy kiểm tra nguồn tải và đường dẫn.")
        elif not QDesktopServices.openUrl(QUrl.fromLocalFile(str(file))):
            m.info("Không mở được tệp. Kiểm tra lại thư mục cài.")
    refresh(editor, model)


def review_saved(editor, mode, model, chosen_ids, force, revision):
    m = editor.m
    chosen_ids = set(chosen_ids)
    rows = editor.rows()
    validate(rows, m.require()["duration"])
    names = parse_names(editor.names)

    if mode < 2:
        settings().setValue("ReviewMode", mode)

    refine = m.options.state().get("polish")

    def run_review(job):
        job.quick = mode == 0
        job.selected_ids = chosen_ids if mode == 2 else None
        job.force_review = force
        job.ollama_revision = revision
        groups = ai.review_clean(rows, names, model, job)
        if refine:
            idx = [
                i
                for i, (_, b) in enumerate(groups)
                if b and (mode != 2 or i in chosen_ids)
            ]
            if idx:
                revised, _ = ai.polish([groups[i][1] for i in idx], job, model)
                for i, b in zip(idx, revised, strict=True):
                    groups[i] = (groups[i][0], b)
        return groups, job.review_total, job.reused

    def done(result):
        groups, total, hits = result
        editor.receipt.setText(
            f"{model}"
            + (" • Việt → Việt" if refine else "")
            + f" • AI duyệt {total}/{len(rows)} dòng • Dùng lại {hits} dòng"
        )
        editor.suggest(
            rows,
            groups,
            f"AI cục bộ • {model} • {total} dòng • Dùng lại {hits}"
            + (" • Việt → Việt" if refine else ""),
            selected=chosen_ids if mode == 2 else None,
        )

    return m.run(
        run_review,
        done,
        stage="review",
        args=dict(
            mode=mode,
            model=model,
            chosen_ids=list(chosen_ids),
            force=False,
            revision=revision,
        ),
    )
