"""Skip durations in minutes, seconds and milliseconds. Keep source timestamps."""

import re


def parse_skip(value):
    value = value.strip()
    if re.fullmatch(r"[0-9]+:[0-5][0-9]:[0-5][0-9]", value):
        h, m, s = map(int, value.split(":"))
        return h * 3600 + m * 60 + s
    if not value or value == "0":
        return 0
    m = re.fullmatch(r"([0-9]{1,6}):([0-5]?[0-9])(?:([:.,])([0-9]{1,3}))?", value)
    if not m or (m[3] == ":" and len(m[4]) != 3):
        raise ValueError("Nhập phút:giây hoặc phút:giây:mili giây, ví dụ 2:15:203.")
    return int(m[1]) * 60 + int(m[2]) + int((m[4] or "0").ljust(3, "0")) / 1000


def bounds(duration, intro, outro):
    start = parse_skip(intro)
    stop = round(duration - parse_skip(outro), 3)
    if stop <= start:
        raise ValueError("Tổng thời gian bỏ qua phải ngắn hơn video.")
    return start, stop


def clip_rows(rows, span):
    start, stop = span
    result = [
        dict(r, start=max(start, r["start"]), end=min(stop, r["end"]))
        for r in rows
        if r["start"] < stop and r["end"] > start
    ]
    if not result:
        raise ValueError(
            "Không có phụ đề trong khoảng đã chọn. Kiểm tra lại thời lượng đầu và cuối phim."
        )
    return result
