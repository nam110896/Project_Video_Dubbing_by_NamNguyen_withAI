"""Consistent film names for user-visible exports."""
import re
from pathlib import Path
from .subtitle_manager import transcript_txt

_RESERVED = {"CON", "PRN", "AUX", "NUL", *("COM" + str(i) for i in range(1, 10)),
             *("LPT" + str(i) for i in range(1, 10))}


def safe_name(name):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(name)).strip(" .")
    if not name:
        return "video"
    if name.split(".")[0].upper() in _RESERVED:
        name = "_" + name
    return name


def film_from_path(path):
    return safe_name(Path(path).stem)


def film_from_transcript(path):
    name = re.sub(r"_(?:transcript(?:_VI)?|raw_ocr|cleaned_ocr)(?: \(\d+\))?$", "", Path(path).stem, flags=re.I)
    return safe_name(name)


def film_from_window(window, fallback="video"):
    if window.video:
        name = window.output.name.text().strip()
        if name.lower().endswith(".mp4"):
            name = name[:-4]
        return safe_name(name or film_from_path(window.video["path"]))
    return safe_name(fallback)


def available_file(path):
    path = Path(path)
    for n in range(1, 100000):
        candidate = path if n == 1 else path.with_name(f"{path.stem} ({n}){path.suffix}")
        if not candidate.exists():
            return candidate
    raise ValueError("Quá nhiều tệp trùng tên. Chọn tên khác.")


def publish_mp4(video, rows, parent, name, job):
    """Publish a verified MP4 and matching transcript in a new, exclusive folder.

    The caller stages a complete MP4 on the same volume. A collision creates
    a numbered folder, preserving all earlier exports.
    """
    name = safe_name(name)
    parent, video = Path(parent), Path(video)
    # Write before creating the final folder, so a transcript failure leaves
    # no published output. The staging folder belongs to the caller.
    txt = video.parent / (name + "_transcript.txt")
    standalone=getattr(job,"standalone_track",False) or getattr(job,"existing_transcript",False)
    if not standalone:transcript_txt(txt, rows)
    report = None
    if getattr(job, "run_info", None):
        from .narration import report_file
        report = video.parent / (name + "_thong_tin.txt")
        report.write_text(report_file(job, video, rows), encoding="utf-8-sig")
    job.check()
    for n in range(1, 100000):
        folder = parent / (name if n == 1 else f"{name} ({n})")
        created = False
        try:
            folder.mkdir()
            created = True
        except FileExistsError:
            track = getattr(job, "track", None)
            if not track or track.parent != folder:
                continue
        mp4 = folder / (name + ("_EN.mp4" if getattr(job,"audio_language","vi")=="en" else "_VI.mp4"))
        items = [] if standalone else [(txt, folder / txt.name)]
        if report:
            items.append((report, folder / report.name))
        items.append((video, mp4))
        reserved = []
        try:
            for _, dst in items:
                with dst.open("xb"):
                    reserved.append(dst)
            for src, dst in items:
                src.replace(dst)
        except FileExistsError:
            for dst in reserved:
                dst.unlink(missing_ok=True)
            continue
        except BaseException:
            for dst in reserved:
                dst.unlink(missing_ok=True)
            if created:
                folder.rmdir()
            raise
        from .local229 import remember
        remember(*reserved)
        return mp4
    raise ValueError("Quá nhiều thư mục trùng tên. Chọn tên khác.")
