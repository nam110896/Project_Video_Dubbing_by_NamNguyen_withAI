"""Schedule measured voice clips on one track without cutting samples."""

import math
import uuid
import soundfile as sf
from config.settings import digest


def ms(t):
    return round(t * 1000)


def windows(starts, ends, lengths, limit, reach):
    """Reserve adjacent free space equally, then give unused space to the other side."""
    n = len(starts)
    shortage = [max(0, d - (b - a)) for a, b, d in zip(starts, ends, lengths)]
    left = [0] * n
    right = [0] * n
    for _ in range(2):
        for i in range(n + 1):
            gap = max(0, (starts[i] if i < n else limit) - (ends[i - 1] if i else 0))
            free = gap - (right[i - 1] if i else 0) - (left[i] if i < n else 0)
            if free <= 0:
                continue
            a = (
                min(
                    reach - right[i - 1],
                    max(0, shortage[i - 1] - right[i - 1] - left[i - 1]),
                )
                if i
                else 0
            )
            b = (
                min(reach - left[i], max(0, shortage[i] - left[i] - right[i]))
                if i < n
                else 0
            )
            if not _:
                if i:
                    a = min(a, (shortage[i - 1] + 1) // 2)
                if i < n:
                    b = min(b, shortage[i] // 2)
            give_a = min(a, max((free + 1) // 2, free - b))
            give_b = min(b, free - give_a)
            if i:
                right[i - 1] += give_a
            if i < n:
                left[i] += give_b
    return [(s - l, e + r) for s, e, l, r in zip(starts, ends, left, right)]


def place(targets, lengths, limit):
    # Isotonic regression of start offsets minimizes the squared displacement.
    blocks = []
    offset = 0
    for i, (start, width) in enumerate(zip(targets, lengths, strict=True)):
        blocks.append([start - offset, 1])
        offset += width
        while (
            len(blocks) > 1
            and blocks[-2][0] * blocks[-1][1] > blocks[-1][0] * blocks[-2][1]
        ):
            s, n = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += n
    out = []
    offset = 0
    slack = max(0, limit - sum(lengths))
    for s, n in blocks:
        base = max(0, min(slack, round(s / n)))
        for _ in range(n):
            out.append(offset + base)
            offset += lengths[len(out) - 1]
    return out


def bounded(targets, starts, lengths, limit):
    """Keep starts within six seconds. Relax separation only if the earliest
    possible non-overlapping schedule would breach that bound."""
    widths = lengths.copy()
    earliest = []
    for i, start in enumerate(starts):
        lower = max(0, start - 6000)
        if i:
            needed = earliest[-1] + widths[i - 1]
            if needed > start + 6000:
                widths[i - 1] = start + 6000 - earliest[-1]
            lower = max(lower, earliest[-1] + widths[i - 1])
        earliest.append(lower)
    horizon = max(limit, max(a + d for a, d in zip(earliest, lengths)))
    latest = [min(s + 6000, horizon - d) for s, d in zip(starts, lengths)]
    for i in reversed(range(len(starts) - 1)):
        latest[i] = min(latest[i], latest[i + 1] - widths[i])
    out = place(targets, widths, horizon)
    for i in range(len(out)):
        lower = max(earliest[i], out[i - 1] + widths[i - 1] if i else 0)
        out[i] = min(latest[i], max(lower, out[i]))
    return out


def duration(p):
    f = sf.info(str(p))
    if not f.frames:
        raise ValueError("Tệp giọng đọc trống.")
    return math.ceil(f.frames * 1000 / f.samplerate)


def paced(path, factor, job):
    if factor <= 1:
        return path
    stat = path.stat()
    target = path.parent / (
        digest(["pace17", path.name, stat.st_size, stat.st_mtime_ns, factor])
        + ".pace.wav"
    )
    try:
        duration(target)
    except (OSError, RuntimeError, ValueError):
        tmp = target.with_name(uuid.uuid4().hex + ".wav")
        try:
            job.run(
                ["-i", path, "-af", f"atempo={factor:.8f}", "-ar", 24000, "-ac", 1, tmp]
            )
            job.check()
            duration(tmp)
            tmp.replace(target)
            if hasattr(job, "created"):
                job.created(target)
        finally:
            tmp.unlink(missing_ok=True)
    return target


def align(rows, paths, seconds, options, job):
    if not rows or len(paths) != len(rows):
        raise ValueError("Cần đủ giọng đọc cho từng dòng.")
    fixed = any(r.get("bo_locked") for r in rows)
    anchors = [r.get("anchor", [r["start"], r["end"]]) for r in rows]
    starts = [ms(a) for a, b in anchors]
    ends = [ms(b) for a, b in anchors]
    if starts != sorted(starts):
        raise ValueError("Hãy sắp xếp phụ đề theo thời gian bắt đầu.")
    limit = max(ms(seconds), max(ends))
    pause = max(0, ms(options.get("pause", 0)))
    ends = [max(a + 1, b - pause) for a, b in zip(starts, ends)]
    reach = ms(options.get("reach", 1))
    base = options.get("rate", 1.0)
    cap = min(1.35, options.get("high", 1.35))
    if not 0 < base <= cap:
        raise ValueError("Tốc độ gốc phải nằm trong giới hạn 1,35×.")
    lengths = []
    for p in paths:
        job.check()
        lengths.append(duration(p))

    clips = list(paths)
    speeds = [base] * len(rows)
    slots = (
        list(zip(starts, ends))
        if fixed
        else windows(starts, ends, lengths, limit, reach)
    )

    def adjust(i, rate):
        job.check()
        rate = min(rate, cap)
        if rate <= speeds[i] + 1e-7:
            return
        factor = math.floor(rate / base * 1e8 + 1e-6) / 1e8
        p = paced(paths[i], factor, job)
        size = duration(p)
        if size < lengths[i]:
            clips[i], lengths[i], speeds[i] = p, size, rate

    for i, (a, b) in enumerate(slots):
        job.check()
        job.report((i + 1) / len(rows), f"Căn lời thoại • {i + 1}/{len(rows)}")
        if lengths[i] > b - a:
            if base < 1.25 and lengths[i] * base <= (b - a) * 1.25:
                adjust(i, 1.25)
            if lengths[i] > b - a:
                adjust(i, cap)
    if fixed:
        # Keep BO anchors. Insert silence instead of deleting syllables.
        result = []
        for i, r in enumerate(rows):
            end = starts[i] + lengths[i]
            for a, b in sorted(r.get("bo_mute", [])):
                if ms(a) < end and ms(b) > starts[i]:
                    end += max(0, ms(b) - max(ms(a), starts[i]))
            result.append(
                dict(
                    r,
                    start=starts[i] / 1000,
                    end=max(end / 1000, anchors[i][1]),
                    anchor=list(anchors[i]),
                    pace=speeds[i],
                )
            )
        tail = max(r["end"] for r in result)
        if tail > seconds:
            result[-1]["end"] = tail + max(0.12, options.get("fade", 0) + 0.05)
        return result, clips
    # If the entire track cannot fit, borrow time from nearby speech too.
    excess = sum(lengths) - limit
    if excess > 0:
        order = sorted(range(len(rows)), key=lambda i: -lengths[i])
        for rate in [1.25, cap]:
            for i in order:
                if excess <= 0:
                    break
                old = lengths[i]
                adjust(i, rate)
                excess -= old - lengths[i]
    # Accelerate only congested runs before permitting simultaneous voices.
    if options.get("overlap", True):
        for rate in (1.25, cap):
            earliest = 0
            first = 0
            busy = set()
            for i, start in enumerate(starts):
                if earliest <= max(0, start - 6000):
                    first = i
                    earliest = max(0, start - 6000)
                if earliest > start + 6000:
                    busy.update(range(first, i))
                    first = i
                earliest += lengths[i]
            for i in sorted(busy):
                adjust(i, rate)
    # Re-center each line using only the time needed after stretching.
    targets = []
    for (a, b), s, e, d in zip(slots, starts, ends, lengths):
        desired = min(s, round((s + e - d) / 2))
        targets.append(max(a, min(desired, b - d)) if d <= b - a else desired)
    fade = ms(options.get("fade", 0))
    positions = (
        bounded(targets, starts, lengths, limit)
        if options.get("overlap", True)
        else place(targets, lengths, limit)
    )
    last_sample = max(a + d for a, d in zip(positions, lengths))
    limit = max(limit, last_sample)
    result = []
    for i, (r, s, d) in enumerate(zip(rows, positions, lengths, strict=True)):
        job.check()
        latest = positions[i + 1] if i + 1 < len(rows) else limit
        end = max(s + d, min(ends[i], latest))
        if (
            i == len(rows) - 1
            and (options.get("extend", True) or last_sample > ms(seconds))
            and (last_sample + fade > limit or last_sample > ms(seconds))
        ):
            end = max(end, last_sample + max(120, fade + 50))
        result.append(
            dict(
                r,
                start=s / 1000,
                end=end / 1000,
                anchor=list(anchors[i]),
                pace=speeds[i],
            )
        )
    return result, clips


def summary(rows, seconds):
    moved = sum((r["start"], r["end"]) != tuple(r["anchor"]) for r in rows)
    fast = sum(r["pace"] > 1.00001 for r in rows)
    overlap = sum(a["end"] > b["start"] for a, b in zip(rows, rows[1:]))
    extra = max(0, rows[-1]["end"] - seconds)
    return f"Đã căn {moved}/{len(rows)} dòng • {fast} dòng trên 1× • Tối đa {max(r['pace'] for r in rows):.2f}× • {overlap} chỗ chồng • Thêm {extra:.2f} giây cuối"
