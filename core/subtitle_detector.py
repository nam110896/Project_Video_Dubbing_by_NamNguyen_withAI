from collections import Counter
from pathlib import Path
import json
from config.settings import DATA, digest
from .ocr_engine import OCR, FOREIGN
from .precision import DEEP, verify, EN_DEEP, verify_english
from .subtitle_manager import save, srt
from .subtitle_processor import cue


def region(video, job):
    engine = OCR()
    bands = Counter()
    with stream(
        video, (0, 0, 1, 1), 15 / min(60, video["duration"]), 0, job, 15
    ) as frames:
        for i, img in enumerate(frames):
            job.check()
            h, w = img.shape[:2]
            for x, y, r, b in engine.boxes(img):
                if r - x > w * 0.09 and abs((x + r) / 2 / w - 0.5) < 0.23:
                    k = round((y + b) / 2 / h * 12)
                    bands[k] += (1 + k / 24) * (r - x) / w
            job.report((i + 1) / 15, "Dò vị trí chữ")
    if not bands:
        return (0, 0.75, 1, 1), "Không đủ mẫu. Đã chọn 25% dưới cùng."
    mid = bands.most_common(1)[0][0] / 12
    return (
        0,
        max(0, mid - 0.15),
        1,
        min(1, mid + 0.13),
    ), "Kiểm tra vùng xanh trước khi quét."


from .frame_stream import stream
from .proof import proposals, merit
from .finishing import quality, suggest
from .continuity import Screen, combine, equivalent
import time


def clean_scan(rows, dedupe):
    usable = [
        r for group, chosen in proposals(rows) if chosen is not None for r in group
    ]
    if not dedupe:
        return usable
    output = []
    for group, best in proposals(usable):
        if not best:
            output.extend(group)
        elif len(group) == 1:
            output.extend(group)
        else:
            from .multiline34 import fragment
            winner = max(group, key=quality)
            for candidate in group:
                if fragment(winner["text"],candidate["text"]) and candidate["confidence"]>=.55:
                    winner = candidate
            output.append(
                dict(
                    winner,
                    start=group[0]["start"],
                    end=best["end"],
                    confidence=min(0.76, winner["confidence"]),
                )
            )

    return [winner for _, winner in suggest(combine(output, True))]


def scan(
    video,
    roi,
    backend,
    fps,
    threshold,
    job,
    resume=False,
    folder=DATA,
    dedupe=True,
    keep_raw=False,
    filter_noise=False,
    span=None,
    safe_clean=False,
    before_frames=None,
):
    begin, dur = span or (0, video["duration"])
    if not 0 <= begin < dur <= video["duration"] + 0.0005:
        raise ValueError("Khoảng đọc nằm ngoài thời lượng video.")
    length = dur - begin
    if fps not in (0.2, 1 / 3, 0.5, 1, 2, 5, 10):
        raise ValueError("Tần suất không hợp lệ.")
    from .chinese import LANGS, stabilize

    chinese = backend in LANGS
    foreign = backend in FOREIGN
    from .performance18 import guard, boundary
    boundary()
    guard(job,0)
    screen = Screen(OCR(backend), threshold)
    hz = 10 if fps > 1 else fps
    step = round(hz / fps)
    key = digest(["v13", video["key"], roi, backend, float(fps), threshold, dedupe])
    if safe_clean:key=digest([key,"clean302"])
    if chinese:
        key = digest([key, "zh212"])
    if video.get("masks"):
        key = digest([key, video["masks"]])
    if span:
        key = digest([key, begin, dur])
    if fps == 1:
        key = digest([key, "one-second"])
    local=getattr(job,"checkpoint",None)
    cp = Path(local or folder) / ("ocr-" + key + ".json")
    root=getattr(job,"project_root",None)
    if root:
        from .subtitle_manager import atomic
        folder=root/"State"/"Scans"
        folder.mkdir(exist_ok=True)
        if local:
            marker=local/"scan.json"
            if marker.exists() and json.loads(marker.read_text("utf8"))["file"]!=cp.name:
                raise ValueError("Cấu hình quét khác lần trước. Chọn đúng bộ OCR, vùng chữ và tần suất hoặc tạo lượt mới.")
            if not cp.exists() and (folder/cp.name).exists():
                atomic(cp,(folder/cp.name).read_text("utf8"))
            elif not cp.exists() and any(local.glob("ocr-*.json")):
                raise ValueError("Không khớp mốc OCR đã lưu. Hãy kiểm tra cấu hình trên máy này.")
    if local and cp.exists():resume=True
    elif local and resume and getattr(job,"legacy_scan",False):
        original=Path(folder)/cp.name
        if original.exists():
            from .subtitle_manager import atomic
            atomic(cp,original.read_text("utf8"))
    rows = []
    prev = ("", 0, 0)
    i = 0
    legacy = Path(folder) / (
        "ocr-" + digest([video["key"], roi, backend, int(fps), threshold]) + ".json"
    )
    if resume and cp.exists():
        state = json.loads(cp.read_text("utf8"))
        rows, prev, i = state["raw"], state["prev"], state["next_sample"]

    elif (
        resume and not span and not video.get("masks") and fps > 1 and legacy.is_file()
    ):
        state = json.loads(legacy.read_text("utf8"))
        rows, prev, i = state["rows"], state["prev"], state["next_sample"]

    def checkpoint():
        save(
            cp,
            rows if foreign or safe_clean else combine(rows, dedupe),
            raw=rows,
            prev=prev,
            next_sample=i,
        )
        if root and local:
            atomic(marker,json.dumps(dict(file=cp.name,next_sample=i,fps=fps,duration=length)))
        if not local and hasattr(job, "created"):
            job.created(cp)

    last_preview = -10
    start = max(0, i - 1) * step
    if i / fps < length:
        try:
            with stream(
                video, roi, hz, begin + start / hz, job, stop=dur if span else None
            ) as frames:
                buf = {}
                for k, img in enumerate(frames, start):
                    if k / hz >= length:
                        break
                    if k % step or k < i * step:
                        if k > (i - 1) * step:
                            buf[k] = img
                        continue
                    now = round(begin + k / hz, 6)
                    current = screen.read(img, now)
                    text, score, _ = current
                    partial = (foreign or backend == DEEP) and getattr(screen.engine,"incomplete",False)

                    def matches(a, b):
                        if not a[0] or not b[0]:
                            return not a[0] and not b[0]
                        return (
                            equivalent(a[0], b[0])
                            if dedupe and not foreign and not safe_clean
                            else a[0] == b[0]
                        )

                    if not matches(prev, current):
                        at = now
                        if i and fps > 1:
                            left, right = k - step, k
                            while right - left > 1:
                                job.check()
                                mid = (left + right) // 2
                                probe = screen.engine.read(
                                    buf[mid], (0, 0, 1, 1), threshold
                                )
                                if matches(prev, probe):
                                    left = mid
                                else:
                                    right = mid
                            at = begin + right / hz
                        if prev[0] and rows:
                            rows[-1]["end"] = round(at, 3)
                        if text:
                            rows.append(cue(at, min(now + 1 / fps, dur), text, score))
                            if partial:
                                rows[-1]["incomplete"] = True
                    elif text and rows:
                        rows[-1]["end"] = round(min(now + 1 / fps, dur), 3)
                        if (score > rows[-1]["confidence"] if foreign else merit(cue(now, now + 1 / fps, text, score)) > merit(
                            dict(rows[-1], start=now, end=now + 1 / fps)
                        )):
                            rows[-1].update(text=text, original=text, confidence=score)
                            if not partial:
                                rows[-1].pop("incomplete",None)
                    prev = current
                    i += 1
                    buf.clear()
                    if i % max(1, round(fps * 15)) == 0:
                        checkpoint()
                        guard(job,min(1,i/fps/length)*(0.65 if backend in (DEEP,EN_DEEP) else 1))
                    if (
                        hasattr(job, "preview")
                        and time.monotonic() - last_preview > 0.4
                    ):
                        job.preview(img, now, text)
                        last_preview = time.monotonic()
                    job.report(
                        min(1, i / fps / length) * (0.65 if backend in (DEEP,EN_DEEP) else 1),
                        f"OCR • {len(rows)} dòng • Bỏ qua {screen.hits} hình giống nhau",
                    )
        finally:
            checkpoint()
    from .transcript_cleanup import symbol_noise

    candidates = rows
    if rows and before_frames is not None and backend in (DEEP, EN_DEEP):
        job.check()
        job.report(.65, f"Thanh lọc trước đối chiếu • {len(rows)} dòng")
        candidates = before_frames(rows)
        job.check()
        if not candidates:
            raise ValueError("Không còn câu sau Thanh lọc. Tắt lọc nhiễu rồi tiếp tục bản quét.")
        job.report(.65, f"Thanh lọc • {len(rows)} → {len(candidates)} dòng • Chuẩn bị đối chiếu")
    checked = (
        (verify_english if backend==EN_DEEP else verify)(candidates, video, roi, screen.engine, threshold, job)
        if backend in (DEEP,EN_DEEP)
        else rows
    )
    if backend in (DEEP,EN_DEEP):
        job.report(1, "Hoàn tất đối chiếu khung hình")
    filtered = checked if safe_clean else [r for r in checked if not symbol_noise(r["text"])]
    if filter_noise and not chinese and not safe_clean:
        from .noise import proposals as remove_noise

        filtered = [b for _, b in remove_noise(filtered, not foreign) if b]
    result = (
        stabilize(filtered)
        if chinese
        else (filtered if foreign or safe_clean else clean_scan(filtered, dedupe))
    )
    if foreign or backend == DEEP:
        for item in result:
            if item.get("incomplete"):
                item.update(status="ocr", review="Needs Review • Có thể thiếu dòng", confidence=min(.45,threshold*.8))
    if rows and not result and filter_noise:
        raise ValueError(
            "Không còn câu sau khi lọc. Bỏ chọn tự lọc rồi nhấn Tiếp tục bản quét để kiểm tra."
        )
    if result:
        save(Path(folder) / ("raw-" + key + ".json"), rows)
        if hasattr(job, "created"):
            job.created(Path(folder) / ("raw-" + key + ".json"))
    if not result:
        raise ValueError("Không thấy chữ. Chọn lại vùng hoặc tăng số mẫu mỗi giây.")
    if root:
        atomic(folder/cp.name,cp.read_text("utf8"))
        srt(folder/cp.with_suffix(".srt").name,result,sequential=True)
    srt(cp.with_suffix(".srt"), result, sequential=True)
    if hasattr(job, "created"):
        job.created(cp.with_suffix(".srt"))
    return (result, rows) if keep_raw else result
