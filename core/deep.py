from . import lab
from .subtitle_detector import scan
from .subtitle_manager import transcript_txt, srt, validate
from .export_names import film_from_path
from .ocr_engine import FOREIGN
from .finishing import filter_dialogue
from .subtitle_processor import alike
from config.settings import digest
import time, logging


def process(
    home, v, roi, backend, fps, threshold, span, model, j, names="", steps=None
):
    steps = steps or dict(first=True, second=True, ai=True)
    home = home / "OCR"
    work = home / str(time.time_ns())
    work.mkdir(parents=True)

    film = film_from_path(v["path"])

    def save(name, rows):
        transcript_txt(work / (film + "_" + name + ".txt"), rows)
        srt(work / (film + "_" + name + ".srt"), rows, sequential=True)

    j.report(0, "Quét phụ đề")
    result, raw = scan(
        v,
        roi,
        backend,
        fps,
        threshold,
        j,
        resume=True,
        folder=home,
        keep_raw=True,
        span=span,
    )
    save("raw_ocr", raw)
    j.report(0.35, "Thanh lọc lần 1")
    good = [
        dict(r, id=i)
        for i, r in enumerate(result, 1)
        if r["text"].strip() and r["confidence"] >= threshold
    ]
    if not steps["first"]:
        good = [dict(r, id=i) for i, r in enumerate(result, 1)]
    if steps["first"] and backend not in FOREIGN:
        good = [x for _, x in filter_dialogue(good, keep_short=True) if x]
    cleaned = []
    for r in good:
        if (
            steps["first"]
            and cleaned
            and abs(r["start"] - cleaned[-1]["end"]) < 0.26
            and alike(r["text"], cleaned[-1]["text"])
        ):
            cleaned[-1]["end"] = r["end"]
        else:
            cleaned.append(r)
    save("cleaned_ocr", cleaned)
    if not cleaned:
        raise ValueError("Chỉ còn kết quả thô. Hạ ngưỡng tin cậy rồi thử lại.")
    if (
        steps["ai"]
        and model != lab.q.NAME
        and not model.startswith(("Ollama/", "llama.cpp/"))
    ):
        raise ValueError("Chỉ sử dụng AI cục bộ cho OCR.")
    cfg = dict(language="Anh" if backend=="Anh • Đa khung" else backend, context=8192, batch=16, prompt=names, mode="ocr")
    doc = lab.Document((work / (film + "_cleaned_ocr.txt")).read_text("utf8"))
    warn = ""
    try:
        count = lab.run(home, doc, model, cfg, j, clean=True) if steps["ai"] else 0
        if count:
            warn = f"{count} câu cần kiểm tra."
    except ValueError as e:
        j.check()
        warn = str(e)
        logging.warning("OCR AI %s", warn)
    if warn:j.keep_pending=True
    values = lab.fetch(home, doc.key, model + "#" + digest(cfg))
    j.report(0.95, "Thanh lọc lần 2")
    final = []
    for r in cleaned:
        j.check()
        t = values.get(r["id"], ("", 0))[0]
        if not steps["ai"]:
            t = r["text"]
        reason = []
        if not t or t.startswith("?") or t == "__DROP__":
            reason.append("AI")
            t = r["text"]
        if steps["second"] and (
            r["end"] - r["start"] < 0.25 or r["end"] - r["start"] > 15
        ):
            reason.append("thời lượng")
        if (
            steps["second"]
            and final
            and (r["start"] < final[-1]["end"] or alike(t, final[-1]["text"]))
        ):
            reason.append("mốc/trùng")
        if r["confidence"] < max(0.8, threshold):
            reason.append("OCR")
        if t != r["text"]:
            reason.append("AI đã sửa")
        final.append(
            dict(
                r,
                text=t,
                review="Needs Review • " + ", ".join(reason) if reason else "OCR",
            )
        )
    if steps.get("polish") and backend not in FOREIGN and final:
        from .local_review import polish
        final, _ = polish(final, j, model.removeprefix("Ollama/"))
    validate(final, v["duration"])
    save("transcript", final)
    from .subtitle_manager import atomic

    atomic(
        work / (film + "_review.txt"),
        "\n".join(
            str(r["id"]) + " " + r["review"] for r in final if r["review"] != "OCR"
        ),
    )
    return work, final, warn
