"""User-visible diagnostics for background jobs."""

import errno
import re
from core.video_reader import Cancelled


def clean(value):
    text = str(value)[:4096]
    text = re.sub(r"(?i)https?://[^\s]+", "[URL]", text)
    text = re.sub(r"(?i)\bBearer\s+\S+", "Bearer ***", text)
    text = re.sub(
        r"""(?i)(\b(?:authorization|cookie|password|api[-_ ]?key|subscription[-_ ]?key|token|secret|access_token|refresh_token|client_secret)["']?\s*[:=]\s*)[^\r\n]+""",
        r"\1***",
        text,
    )
    return " ".join(text.split())[:1600]


def reason(e):
    if isinstance(e, MemoryError):
        return "Không đủ bộ nhớ RAM."
    if getattr(e, "errno", None) == errno.ENOSPC or getattr(e, "winerror", None) == 112:
        return "Ổ đĩa đã đầy. Hãy giải phóng dung lượng rồi thử lại."
    if isinstance(e, ImportError):
        name = clean(getattr(e, "name", "") or e)
        return f"Thiếu thành phần của ứng dụng ({name}). Cài lại bản đầy đủ (Full Setup)."
    for cls, title in [
        (PermissionError, "Không có quyền truy cập hoặc tệp đang được sử dụng"),
        (FileNotFoundError, "Không tìm thấy tệp hoặc thư mục"),
        (TimeoutError, "Đã hết thời gian chờ"),
        (ConnectionError, "Kết nối bị gián đoạn"),
    ]:
        if isinstance(e, cls):
            return title + (
                f" • {clean(e.filename)}" if getattr(e, "filename", None) else ""
            )
    text = clean(e)
    if not text:
        return f"{type(e).__name__} • Không có mô tả chi tiết."
    return text if isinstance(e, ValueError) else f"{type(e).__name__} • {text}"


def where(tb, limit=6):
    """Code locations only (file:line), so logs never carry text, paths or keys."""
    spots = []
    while tb:
        code = tb.tb_frame.f_code
        spots.append(f"{code.co_filename.replace(chr(92), '/').rsplit('/', 1)[-1]}:{tb.tb_lineno}")
        tb = tb.tb_next
    return " > ".join(spots[-limit:])


def report(error, step, percent, elapsed, pending):
    stopped = isinstance(error, Cancelled)
    title = "Đã dừng theo yêu cầu" if stopped else "Không thành công"
    cause = "" if stopped else "Lỗi: " + reason(error)
    stage = clean(step)
    lines = [title + (f" • {percent}%" if percent is not None else ""), cause]
    if stage:
        lines.append("Bước gần nhất • " + stage)
    lines.append(elapsed)
    hint = "Đã lưu tiến độ • Tiếp tục tạo giọng bằng nút Tiếp tục" if pending else ""
    lines.append(hint)
    short = " • ".join(filter(None, [lines[0], cause or stage]))
    if len(short) > 150:
        short = short[:147] + "…"
    if hint:
        short += "\n" + hint
    return short, "\n".join(filter(None, lines))
