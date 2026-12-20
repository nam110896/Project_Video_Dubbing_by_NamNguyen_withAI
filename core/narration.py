"""Standalone narration tracks, independent of the current TTS cache."""
from pathlib import Path
import json, re, tempfile, time, os
from config.settings import digest
from .export_names import safe_name, available_file
from .audio_sync import timeline
from .video_reader import probe


def readers(rows, cfg):
    names = cfg["voices"]
    used = dict.fromkeys(names.get(r["speaker"]) or names["A"] for r in rows)
    return " + ".join(re.sub(r"^vi-VN-|Neural$", "", n) for n in used)


def signature(rows):
    return digest([[r["text"], r["speaker"], r.get("bo_mute", [])] for r in rows])


def times(rows):
    return [[round(r[k]*1000) for k in ("start","end")] for r in rows]


def anchors(rows):
    return [[round(x*1000) for x in (r.get("anchor") or [r["start"],r["end"]])] for r in rows]


def setup(job, rows, cfg, parent, name, report=None):
    voice = readers(rows, cfg)
    job.narration = dict(folder=Path(parent)/name, name=name, voice=voice,
                         original=anchors(rows), backend=cfg["backend"],
                         workers=cfg.get("worker_counts", {}).get(cfg["backend"], 1))
    job.run_info = report
    progress = job.report
    job.report = lambda f, msg: progress(f, voice + " • " + msg)


def duration(path, job):
    return float(job.run(["-show_entries","format=duration","-of","default=nw=1:nk=1",path], probe=True))


def archive(job, rows, wav, seconds):
    opt = job.narration
    root = opt["folder"]
    root.mkdir(parents=True,exist_ok=True)
    suffix = safe_name(opt["voice"].replace(" ", ""))[:75]
    base = root / (opt["name"] + "_" + suffix + ".mp3")
    cache=getattr(job,"checkpoint",None)
    receipt=cache/"track.json" if cache else None
    portable=getattr(job,"project_root",None)
    token=digest([signature(rows),times(rows),opt["voice"],opt["backend"],base.name if portable else str(base),seconds])
    if receipt and receipt.is_file():
        try:
            record=json.loads(receipt.read_text("utf8"))
            old=Path(record["file"])
            if portable:
                from .portable16 import inside,checksum
                old=inside(portable,record["file"])
                meta=json.loads(old.with_suffix(".timing.json").read_text("utf8"))
                matches=(meta["text"]==signature(rows) and meta["fitted"]==times(rows) and meta["backend"]==opt["backend"] and meta["voice"]==opt["voice"] and record.get("sha256")==checksum(old,job))
            else:
                matches=record["token"]==token and old.stat().st_mtime_ns==record["modified"]
            if matches and old.parent==root and old.stat().st_size==record["bytes"] and old.with_suffix(".timing.json").is_file():
                job.track=old
                return old
        except (KeyError,ValueError,OSError):pass
    target = available_file(base)
    n = 2
    while target.with_suffix(".timing.json").exists() or target.exists():
        target = base.with_name(f"{base.stem} ({n}).mp3")
        n += 1
    with tempfile.TemporaryDirectory(dir=root) as td:
        tmp = Path(td)/"audio.mp3"
        job.report(.25, "Lưu " + target.name)
        job.run(["-i",wav,"-c:a","libmp3lame","-b:a","128k",tmp],seconds=seconds,lo=.25,hi=.29)
        if abs(duration(tmp,job)-seconds) > .2:
            raise ValueError("Thời lượng MP3 không khớp bản đọc.")
        data = dict(text=signature(rows), original=opt["original"], fitted=times(rows),
                    pace=[r.get("pace",1) for r in rows], duration=seconds, voice=opt["voice"], backend=opt["backend"])
        meta = Path(td)/"timing.json"
        meta.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
        job.check()
        side = target.with_suffix(".timing.json")
        with target.open("xb"):
            pass
        try:
            with side.open("xb"):
                pass
            try:
                os.replace(meta,side)
                os.replace(tmp,target)
            except BaseException:
                side.unlink(missing_ok=True)
                raise
        except BaseException:
            target.unlink(missing_ok=True)
            raise
    from .local229 import remember
    remember(target,side)
    if receipt:
        from .subtitle_manager import atomic
        record=dict(token=token,file=str(target),bytes=target.stat().st_size,modified=target.stat().st_mtime_ns)
        if portable:
            from .portable16 import checksum
            record.update(file=target.relative_to(portable).as_posix(),sha256=checksum(target,job))
        atomic(receipt,json.dumps(record))
    job.track = target
    return target


def save_track(job, video, rows, paths, opts):
    root = job.narration["folder"]
    root.mkdir(parents=True, exist_ok=True)
    seconds = max(video["duration"], rows[-1]["end"])
    with tempfile.TemporaryDirectory(dir=root) as td:
        wav = Path(td)/"voice.wav"
        timeline(rows,paths,seconds,wav,job,opts["low"],opts["high"])
        return archive(job,rows,wav,seconds)


def selected(path, rows, video, job):
    path = Path(path)
    if not path.is_file():
        raise ValueError("Không tìm thấy bản đọc. Chọn lại MP3 trong tab Xuất.")
    meta = path.with_suffix(".timing.json")
    if meta.is_file():
        data = json.loads(meta.read_text(encoding="utf-8"))
        if data["text"] != signature(rows) or (anchors(rows) != data["original"] and times(rows) != data["fitted"]):
            raise ValueError("Lời thoại hoặc mốc thời gian đã đổi. Chọn bản đọc khớp hoặc tạo lại giọng.")
        rows = [dict(r,start=a/1000,end=b/1000,anchor=[x/1000,y/1000],pace=speed)
                for r,(a,b),(x,y),speed in zip(rows,data["fitted"],data["original"],data["pace"],strict=True)]
    expected = max(video["duration"],rows[-1]["end"])
    if abs(duration(path,job)-expected) > .3:
        raise ValueError("MP3 khác thời lượng phim. Chọn bản đọc đã căn thời gian cho phim này.")
    job.track = path
    return rows


def clock(seconds):
    n = int(seconds)
    return f"{n//3600:02}:{n//60%60:02}:{n%60:02}.{int(seconds*1000)%1000:03}"


def report_file(job, video, rows):
    data = job.run_info
    opt = job.narration
    info = probe(video,job)
    lines = [
        "Quy trình • " + data["mode"],
        "Người đọc • " + opt["voice"],
        "Bộ đọc • " + opt["backend"],
        "Bản đọc • " + str(job.track),
        f"Số luồng tối đa đã đặt • {opt['workers']}",
        f"Luồng TTS được cấp ban đầu • {getattr(job,'tts_slots',0)} (0 nếu dùng toàn bộ bộ nhớ đệm)",
        f"Số đoạn • {len(rows)}",
        "Thời gian xử lý • " + clock(time.monotonic()-data["start"]),
        "Thời lượng MP4 • " + clock(info["duration"]),
        f"Dung lượng MP4 • {video.stat().st_size/1048576:.2f} MiB ({video.stat().st_size} byte)",
        f"Tốc độ khung hình MP4 • {info['fps']:.3f} FPS",
        "Tần suất OCR • " + data["rate"],
        "Kiểm duyệt AI • " + data["review"],
        "Ngôn ngữ đầu vào • " + data["source"],
    ]
    return "\n".join(lines)+"\n"
