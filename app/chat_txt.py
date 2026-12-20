"""User-mediated ChatGPT file exchange. Never upload content from the app."""
from core import local229 as store

from pathlib import Path
import re
from PySide6.QtWidgets import QDialog
from config.settings import ROOT, digest
from core.subtitle_manager import atomic, stamp, validate
from core.local_review import suggestion
from core.vietcheck import marker
from .widgets import (
    QApplication,
    QVBoxLayout,
    QFileDialog,
    QDesktopServices,
    QUrl,
    label,
    row,
    btn,
    folder,
)

PROMPT = (ROOT / "app" / "Mau_lenh_VietCheck_v6.txt").read_text("utf-8-sig")
SKILL = ROOT / "app" / "Skill_VietCheck_v6.md"


def parse_v6(rows, lines):
    n = len(rows)
    if not re.fullmatch(rf"V6\s*\|\s*{n}", lines[1], re.I) or len(lines) != n + 2:
        raise ValueError(
            f"Cần V6 | {n} và đủ {n} dòng. Tìm thấy {len(lines) - 2} dòng."
        )
    groups = []
    for i, (r, line) in enumerate(zip(rows, lines[2:]), 1):
        fields = [x.strip() for x in line.split("|", 4)]
        if "-->" in fields[0]:
            fields = [""] + [x.strip() for x in line.split("|", 3)]
        if len(fields) != 5:
            raise ValueError(f"Kiểm tra ID {i}. Cần đúng thứ tự và 5 cột.")
        _, time, role, action, t = fields
        expected = stamp(r["start"]) + " --> " + stamp(r["end"])
        if time != expected or role != "Vai " + r["speaker"]:
            raise ValueError(
                f"ID {i} sai thời gian hoặc vai. Cần {expected} | Vai {r['speaker']}."
            )
        original = " ".join(r["text"].split())
        if action == "BO":
            if t != original:
                raise ValueError(f"ID {i} đề nghị bỏ phải chép nguyên lời gốc.")
            b = None
        elif action in ("GIU", "XEM") and t:
            if t != original and (
                "|" in t
                or "-->" in t
                or marker(t)
                or "__drop__" in t.casefold()
                or t == "DROP"
            ):
                raise ValueError(f"ID {i} có ký hiệu lạ trong lời thoại.")
            if action == "XEM":
                b = dict(r, text=t, uncertain=True)
            elif t == original:
                b = r
            else:
                b = dict(r, text=t, uncertain=bool(suggestion(r, t).get("uncertain")))
        else:
            raise ValueError(f"ID {i} cần GIU, XEM hoặc BO và đúng lời thoại.")
        groups.append(([r], b))
    if not any(b for _, b in groups):
        raise ValueError("Tệp đề nghị bỏ tất cả. Bảng gốc được giữ nguyên.")
    return groups


def key(rows):
    return (
        "VIETCHECK-"
        + digest(
            [
                [stamp(r["start"]), stamp(r["end"]), r["speaker"], r["text"]]
                for r in rows
            ]
        )[:16]
    )


def package(rows, names=""):
    lines = "\n".join(
        f"{i} | {stamp(r['start'])} --> {stamp(r['end'])} | Vai {r['speaker']} | {' '.join(r['text'].split())}"
        for i, r in enumerate(rows, 1)
    )
    return f"""YÊU CẦU VIETCHECK V6
Số ID đầu vào từ 1 đến {len(rows)}. Không cần mã trong kết quả.
{SKILL.read_text("utf-8-sig")}

DỮ LIỆU TÊN RIÊNG
{names}

DỮ LIỆU PHỤ ĐỀ • ID | Thời gian | Vai | Lời thoại
{lines}
"""


def is_result(answer):
    lines = [x.strip() for x in answer.lstrip("\ufeff").splitlines() if x.strip()]
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if not lines:
        return False
    return bool(re.match(r"VIETCHECK-|V6\s*\||BO\s*\|", lines[0], re.I)
                or re.search(r"-->.*\|\s*Vai [ABC]\s*\|\s*(GIU|XEM|BO)\s*\|", lines[0])
                or re.fullmatch(r"\d+\s*\|\s*[^|]+", lines[0]))


def parse(rows, answer):
    lines = [
        line.strip() for line in answer.lstrip("\ufeff").splitlines() if line.strip()
    ]
    if lines and lines[0] in ("MÃ YÊU CẦU", "YÊU CẦU VIETCHECK V6"):
        raise ValueError(
            "Đây là tệp yêu cầu, chưa phải kết quả. Hãy yêu cầu AI trả đủ 5 cột GIU, XEM hoặc BO theo v6."
        )
    if lines and lines[0].startswith("```") and lines[-1] == "```":
        lines = lines[1:-1]
    if lines and lines[0].upper().startswith("VIETCHECK-"):
        lines = lines[1:]
    if not lines:
        raise ValueError("Tệp kết quả rỗng.")
    # Optional header and code; validate the actual data structure instead.
    if re.search(r"-->.*\|\s*Vai [ABC]\s*\|\s*(GIU|XEM|BO)\s*\|", lines[0]):
        lines.insert(0, f"V6 | {len(rows)}")
    lines.insert(0, "")
    if len(lines) > 1 and lines[1].upper().startswith("V6"):
        return parse_v6(rows, lines)
    modern = len(lines) > 1 and bool(re.match(r"^BO\s*\|", lines[1], re.I))
    if modern:
        header = lines[1].split("|", 1)[1].strip()
        if not re.fullmatch(r"0|[1-9]\d*(?:\s*,\s*[1-9]\d*)*", header):
            raise ValueError("Dòng 2 cần BO | 0 hoặc BO | 1,3,5.")
        ids = [] if header == "0" else [int(x) for x in header.split(",")]
        if ids != sorted(set(ids)) or any(i > len(rows) for i in ids):
            raise ValueError("Danh sách BO có ID trùng, sai thứ tự hoặc ngoài bảng.")
        removed = set(ids)
        if len(lines) - 2 + len(ids) != len(rows):
            raise ValueError(
                "Tổng số câu giữ và ID loại không khớp. Yêu cầu ChatGPT kiểm tra đủ ID."
            )
        kept = iter(lines[2:])
        lines = [lines[0]] + [
            f"{i} | __DROP__" if i in removed else next(kept)
            for i in range(1, len(rows) + 1)
        ]
    elif len(lines) != len(rows) + 1:
        raise ValueError("Tệp thiếu ID. Cần dòng BO của v4 hoặc đủ mọi ID của v3.")
    groups = []
    for i, (r, line) in enumerate(zip(rows, lines[1:]), 1):
        m = re.fullmatch(r"(\d+)\s*\|\s*(.+)", line)
        if not m or m[1] != str(i) or not m[2].strip():
            raise ValueError(f"Kiểm tra ID {i}. Định dạng cần là {i} | Lời thoại.")
        t = m[2].strip()
        if (
            "-->" in t
            or re.match(r"\[?Vai [ABC](?:\]|\s*\|)", t)
            or marker(t)
            or t == "?"
            and t != r["text"]
        ):
            raise ValueError(
                f"Dòng {i} chỉ được chứa lời thoại hoặc nằm trong danh sách BO."
            )
        if re.fullmatch(r"(?:_+|\[|\*)?DROP(?:_+|\]|\*)?", t, re.I):
            t = "__DROP__"
        elif "__drop__" in t.casefold():
            raise ValueError(
                f"ID {i} chứa dấu DROP lẫn lời thoại. Vui lòng kiểm tra lại."
            )
        if modern and t == "__DROP__" and i not in removed:
            raise ValueError(f"ID {i} cần nằm trong danh sách BO.")
        if t == "__DROP__":
            b = None
        elif t == r["text"]:
            b = r
        else:
            test = suggestion(r, t)
            b = dict(r, text=t, uncertain=bool(test.get("uncertain")))
        groups.append(([r], b))
    if not any(b for g, b in groups):
        raise ValueError("Tệp đề nghị xóa toàn bộ lời thoại. Đã giữ nguyên bảng.")
    return groups


def launch(editor):
    m = editor.m
    rows = editor.rows()
    validate(rows, m.require()["duration"])
    d = QDialog(editor)
    d.setWindowTitle("AI TXT • VietCheck v6")
    d.resize(615, 370)
    box = QVBoxLayout(d)
    box.addWidget(
        label(
            f"{len(rows)} dòng • Dùng ChatGPT, DeepSeek hoặc Copilot, không cần khóa API."
        )
    )
    box.addWidget(
        label(
            "1. Lưu TXT chứa hướng dẫn VietCheck v6, tên riêng, vai, mốc thời gian và lời thoại. Yêu cầu sẽ được sao chép vào bộ nhớ tạm."
        )
    )
    note = label("")

    def copy():
        QApplication.clipboard().setText(PROMPT)
        note.setText(
            "Đã sao chép yêu cầu. Đính kèm TXT rồi nhấn Ctrl+V trong AI bạn chọn."
        )

    def save():
        from core.export_names import film_from_window, available_file

        path = QFileDialog.getSaveFileName(
            d, "Tạo yêu cầu AI", str(available_file(Path(m.output.path.text()) / (film_from_window(m) + "_VietCheck.txt"))), "TXT (*.txt)"
        )[0]
        if not path:
            return
        if not path.lower().endswith(".txt"):
            path += ".txt"
        try:
            store.fresh(path)
            atomic(path, package(rows, editor.names))
            store.remember(path)
        except (OSError, ValueError) as e:
            note.setText("Không lưu được tệp. " + str(e))
            return
        copy()
        folder(Path(path).parent)

    row(
        box,
        btn("Tạo TXT và sao chép yêu cầu", save, True),
        btn("Sao chép lại yêu cầu", copy),
    )
    box.addWidget(
        label(
            "2. Đính kèm TXT, dán yêu cầu và gửi. Chỉ bạn mới gửi tệp cho AI. Kiểm tra nội dung riêng tư trước khi gửi. Hạn mức tùy tài khoản."
        )
    )
    box.addWidget(
        btn(
            "Mở ChatGPT", lambda: QDesktopServices.openUrl(QUrl("https://chatgpt.com/"))
        )
    )
    box.addWidget(
        label(
            "3. Tải Ket_qua_VietCheck.txt. Nhập tại đây trên bảng gốc. V6 kiểm tra từng ID, thời gian và vai. Vẫn đọc được v3–v5. BO đã chọn sẵn để bỏ phụ đề và giọng AI. Cần xem chưa được chọn."
        )
    )

    def load():
        path = QFileDialog.getOpenFileName(d, "Nhập kết quả AI", "", "TXT (*.txt)")[0]
        if not path:
            return
        try:
            d.groups = parse(rows, Path(path).read_text("utf-8-sig"))
        except (OSError, ValueError) as e:
            note.setText(str(e))
            return
        d.accept()

    row(box, btn("Nhập kết quả AI", load, True), btn("Đóng", d.reject))
    box.addWidget(note)
    if d.exec():
        editor.suggest(rows, d.groups, "VietCheck TXT • AI")
    d.deleteLater()
