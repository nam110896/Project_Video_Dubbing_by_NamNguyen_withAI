"""Compare duplicate cleaning before and after 3.1.10 on the same synthetic transcript.

The truth is known, so wrong merges and wrong times are counted, not only removed rows.
Run: python scripts/compare_cleaning.py
"""
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from core import cleaning302 as c  # noqa: E402
from test_cleaning3110 import damaged_film, five, make  # noqa: E402

DISTINCT = [("Tôi muốn đi", "Tôi không muốn đi"), ("Còn 12 giây nữa", "Còn 13 giây nữa"), ("Vâng!", "Vâng!"),
            ("Hắn mang con gà về nhà cho ta.", "Hắn mang con gái về nhà cho ta."),
            ("Tôi thích đi học.", "Tôi ghét đi học."), ("Ta đã gặp cô Lan ở nhà.", "Ta đã gặp cô An ở nhà.")]


def sample():
    """400 lines read one to three times, the five-reading case, then pairs that must stay apart."""
    rows, truth = damaged_film(400)
    burst = five()
    shift = rows[-1]["end"] + 10 - burst[0]["start"]
    rows += [dict(r, start=round(r["start"] + shift, 3), end=round(r["end"] + shift, 3)) for r in burst]
    truth.append((None, rows[-5]["start"], rows[-1]["end"]))
    for pair in DISTINCT:
        extra = make(*pair, start=rows[-1]["end"] + 10)
        rows += extra
        truth += [(r["text"], r["start"], r["end"]) for r in extra]
    for i, r in enumerate(rows):
        r["id"] = i + 1
    return rows, truth


def measure(rows, truth, cfg):
    start = time.perf_counter()
    ds = c.analyze(rows, cfg)
    seconds = time.perf_counter() - start
    got = {(r["start"], r["end"]): r["text"] for r in c.result(ds)}
    groups = [d for d in ds if d["best"] and len(d["group"]) > 1]
    starts = {s for _, s, _ in truth}
    return {
        "Số dòng đầu vào": len(rows),
        "Số dòng nhiễu bỏ": sum(d["best"] is None for d in ds),
        "Nhóm trùng": len(groups),
        "Dòng được gộp vào dòng khác": sum(len(d["group"]) - 1 for d in groups),
        "Dòng cần duyệt": sum(bool(d["best"]) and c.doubtful(d) for d in ds),
        "Số câu còn lại": len(got),
        "Số câu đúng phải có": len(truth),
        "Câu đúng cả lời lẫn mốc": sum((s, e) in got and t in (None, got[s, e]) for t, s, e in truth),
        "Gộp nhầm hai câu khác nhau": sum(sum(r["start"] in starts for r in d["group"]) - 1 for d in groups
                                          if sum(r["start"] in starts for r in d["group"]) > 1),
        "Thời gian chạy (giây)": f"{seconds:.2f}",
    }


def main():
    rows, truth = sample()
    new = c.snapshot314()
    old = {k: v for k, v in new.items() if k != "group3110"}
    before, after = (measure(rows, truth, cfg) for cfg in (old, new))
    print("| Chỉ số | Trước | Sau |\n|---|---|---|")
    for name in before:
        print(f"| {name} | {before[name]} | {after[name]} |")


if __name__ == "__main__":
    main()
