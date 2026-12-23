"""Independent audiobook projects, ordered speech caches and bounded-memory export."""
from pathlib import Path
import hashlib
import json
import math
import os
import re
import tempfile
import time

import numpy as np
import soundfile as sf

from config.settings import digest, free
from .export_names import safe_name
from .portable16 import linked
from .subtitle_manager import atomic
from tts.tts_cache import plan, valid

MAX_WORDS = 15
MAX_SOURCE = 4_000_000
PROJECT = "book.json"
BACKENDS = ("VieNeu-TTS", "Piper", "Edge TTS", "Azure", "Google", "Local API")
CLOSING = '\u201d\u2019\u00bb"\')]}'


def words(text):
    return re.findall(r"\S+", text)


def paragraph_text(text):
    return re.split(r"\n[ \t]*\n+", text.replace("\r\n", "\n").replace("\r", "\n"))


def boundary(word):
    word = word.rstrip(CLOSING)
    if word.endswith(("!", "?", "…", "...")):
        return "sentence"
    if word.endswith(".") and not re.fullmatch(r"(?:[A-ZĐ]{1,4}\.|\d+\.)", word):
        return "sentence"
    if word.endswith((",", ";", ":", "—", "–")):
        return "phrase"
    return "chunk"


def split_text(source):
    """Preserve every non-whitespace token, prefer natural boundaries, cap at 15."""
    if not isinstance(source, str) or len(source) > MAX_SOURCE:
        raise ValueError("Văn bản quá lớn. Chia sách thành nhiều dự án/chương (tối đa 4 triệu ký tự).")
    out = []
    for paragraph in paragraph_text(source):
        tokens = words(paragraph)
        pos = 0
        while pos < len(tokens):
            remaining = tokens[pos:pos + MAX_WORDS]
            stops = [i + 1 for i, word in enumerate(remaining) if boundary(word) == "sentence"]
            phrases = [i + 1 for i, word in enumerate(remaining) if i >= 5 and boundary(word) == "phrase"]
            take = stops[-1] if stops else phrases[-1] if phrases and len(tokens) - pos > MAX_WORDS else len(remaining)
            text = " ".join(remaining[:take])
            pos += take
            out.append(dict(text=text, pause="paragraph" if pos == len(tokens) else boundary(remaining[take-1])))
    if not out:
        raise ValueError("Nhập văn bản hoặc chọn tệp TXT trước.")
    return out


def source_key(source):
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def validate_segments(rows):
    if not rows:
        raise ValueError("Bấm Process Transcript trước.")
    for i, row in enumerate(rows, 1):
        text = row.get("text", "")
        if not isinstance(text, str) or not 1 <= len(words(text)) <= MAX_WORDS:
            raise ValueError(f"Đoạn {i}: cần từ 1 đến {MAX_WORDS} chữ.")
        if len(text) > 4000:
            raise ValueError(f"Đoạn {i} quá dài cho bộ đọc. Kiểm tra văn bản.")
        if row.get("pause") not in ("chunk", "phrase", "sentence", "paragraph"):
            raise ValueError(f"Khoảng nghỉ đoạn {i} không hợp lệ.")


def safe_dir(root, name=None):
    root = Path(root)
    if linked(root):
        raise ValueError("Thư mục sách là liên kết.")
    p = root if name is None else root / name
    if linked(p):
        raise ValueError("Thư mục sách chứa liên kết.")
    p.mkdir(parents=True, exist_ok=True)
    return p


def create(root, title):
    root = safe_dir(root)
    stem = safe_name(title or "user")[:52].rstrip(" .") + "_read_project"
    for i in range(1, 10001):
        p = root / (stem if i == 1 else f"{stem} ({i})")
        try:
            p.mkdir()
        except FileExistsError:
            continue
        for name in ("Voices", "Runs", "History", "Logs", "Cache"):
            safe_dir(p, name)
        return p
    raise ValueError("Không thể tạo tên dự án sách.")


def cfg_for_voice(settings):
    backend = settings["backend"]
    voice = settings["voice"].strip()
    rate = float(settings["rate"])
    pitch = float(settings.get("pitch", 0))
    price = float(settings.get("price", 0))
    if (backend not in BACKENDS or not voice or not .5 <= rate <= 1.35
            or not -10 <= pitch <= 10 or not 0 <= price <= 100000):
        raise ValueError("Kiểm tra bộ đọc, giọng, tốc độ và đơn giá.")
    model = settings.get("local_model", "").strip()
    if backend == "Local API" and not model:
        raise ValueError("Nhập model Local API.")
    counts = settings.get("worker_counts", {})
    return dict(backend=backend, voices={"A": voice}, rate=rate,
                pitch=pitch if backend in ("Azure", "Google") else 0, price=price if backend in ("Azure","Google") else 0,
                dict=settings.get("dict", ""), local_model=model,
                nano_steps=8 if settings.get("nano_steps") == 8 else 16,
                worker_counts={b: max(1, min(10, int(counts.get(b, 1)))) for b in BACKENDS})


def validate_options(settings,rows=None):
    if rows and all(r.get("lang")=="en" for r in rows):
        from .reader28 import english_cfg
        english_cfg(settings)
    else:cfg_for_voice(settings)
    for field in ("sentence_pause", "paragraph_pause"):
        if not 0 <= float(settings[field]) <= 3:
            raise ValueError("Khoảng nghỉ cần từ 0 đến 3 giây.")
    if settings["format"] not in ("mp3", "wav"):
        raise ValueError("Định dạng âm thanh phải là MP3 hoặc WAV.")


def clean_options(settings):
    """Whitelist settings; never persist credentials or provider connection data."""
    defaults = dict(backend="VieNeu-TTS", voice="Minh Quân", rate=1.0, pitch=0.0,
                    price=0.0, dict="", local_model="", nano_steps=16,
                    read_mode=0,native_en=False,english="Piper • en_US-lessac-medium",shared=False,smart=True,worker_counts={}, sentence_pause=.18, paragraph_pause=.45, format="mp3")
    clean = {k: settings.get(k, v) for k,v in defaults.items()}
    if clean["backend"] not in ("Azure", "Google"):
        clean["price"] = clean["pitch"] = 0
    return clean


def save(root, title, source, rows, split_key, settings):
    root = Path(root)
    safe_dir(root)
    state = dict(schema=1, title=title, source=source, rows=rows,
                 split_key=split_key, settings=clean_options(settings))
    # book.json is the single atomic source of truth, text files are
    # human-readable mirrors. Allow an edited draft to be saved even if it
    # still needs segmentation/validation before synthesis.
    for name in (PROJECT, "source.txt", "transcript.json"):
        if linked(root/name):
            raise ValueError("Tệp dự án sách là liên kết.")
    if "_read_project" in root.name:
        manifest=root/"project.json"
        if not manifest.exists() and not linked(manifest):
            atomic(manifest,json.dumps(dict(format="VideoDubberBook/1",state=PROJECT,progress="progress.json")))
    atomic(root/PROJECT, json.dumps(state, ensure_ascii=False))
    from tts.pronunciation import export_table
    pauses={"chunk":"Liền","phrase":"Cụm","sentence":"Câu","paragraph":"Đoạn"}
    cells=((str(i),r["text"],str(len(words(r["text"]))),pauses[r["pause"]],r.get("lang","vi").upper()) for i,r in enumerate(rows,1))
    if linked(root/"transcript.txt"):raise ValueError("Transcript là liên kết.")
    export_table(root/"transcript.txt",cells,settings.get("dict",""),suggestions=False)
    if not (root/"source.txt").exists() or (root/"source.txt").read_text("utf8") != source:
        atomic(root/"source.txt", source)
    atomic(root/"transcript.json", json.dumps(rows, ensure_ascii=False, indent=2))
    return state


def load(root):
    root = Path(root)
    if linked(root) or linked(root/PROJECT):
        raise ValueError("Thư mục sách chứa liên kết.")
    obj = json.loads((root/PROJECT).read_text("utf8"))
    if (obj.get("schema") != 1 or not isinstance(obj.get("title"), str)
            or not isinstance(obj.get("source"), str) or len(obj["source"]) > MAX_SOURCE
            or not isinstance(obj.get("rows"), list) or not isinstance(obj.get("settings"), dict)):
        raise ValueError("Dự án sách không hợp lệ.")
    for row in obj["rows"]:
        if not isinstance(row, dict) or not isinstance(row.get("text"), str) or row.get("pause") not in ("chunk","phrase","sentence","paragraph"):
            raise ValueError("Đoạn văn lưu không hợp lệ.")
    for name in ("Voices", "Runs", "History", "Logs", "Cache"):
        safe_dir(root, name)
    obj["settings"] = clean_options(obj["settings"])
    return obj


def run_key(rows, settings):
    from .reader28 import english_cfg
    c = english_cfg(settings) if rows and all(r.get("lang")=="en" for r in rows) else cfg_for_voice(settings)
    if not c.get("native_en"):c.pop("native_en",None)
    from tts.pronunciation import rules
    pattern, replace = rules(settings.get("dict", ""))
    changes = [(i,pattern.sub(replace,r["text"])) for i,r in enumerate(rows) if pattern.search(r["text"])]
    if settings.get("native_en") and any(r.get("lang")=="en" for r in rows):c["native_en"]=True
    if changes: c["pronunciation30"] = changes
    # Performance and pricing do not change audio identity.
    c.pop("price")
    c.pop("worker_counts")
    if any(r.get("lang")=="en" for r in rows):c["english"]=settings.get("english")
    return digest(["book27", rows, c, settings["sentence_pause"], settings["paragraph_pause"], settings["format"]])


def run_path(root, rows, settings):
    return safe_dir(root, "Runs") / (run_key(rows, settings) + ".json")


def read_run(root, rows, settings):
    try:
        p = run_path(root, rows, settings)
        if linked(p):
            raise ValueError("Mốc đọc sách là liên kết.")
        d = json.loads(p.read_text("utf8"))
        return d if isinstance(d, dict) else {}
    except FileNotFoundError:
        return {}


def save_run(path, **data):
    if linked(path):
        raise ValueError("Mốc đọc sách là liên kết.")
    payload=json.dumps(dict(schema=1, updated=time.time(), run=path.stem, **data), ensure_ascii=False)
    atomic(path,payload)
    root=path.parent.parent
    if not linked(root/"progress.json"):atomic(root/"progress.json",payload)
    log=safe_dir(root,"Logs")/"last.json"
    if not linked(log):atomic(log,payload)


def cached_tasks(root, rows, settings, job=None):
    validate_segments(rows)
    validate_options(settings,rows)
    from .reader28 import english_cfg
    only_en=all(r.get("lang")=="en" for r in rows)
    cfg = english_cfg(settings) if only_en else cfg_for_voice(settings)
    folder = safe_dir(root, "Voices")
    tasks, quote = plan([dict(text=r["text"], speaker="A") for r in rows], cfg, folder, job=job)
    indices=[i for i,r in enumerate(rows) if r.get("lang")=="en"]
    if indices and not only_en:
        eng,_=plan([dict(text=rows[i]["text"],speaker="A") for i in indices],english_cfg(settings),folder,job=job)
        for i,t in zip(indices,eng):tasks[i]=t
        quote["ready"]=sum(valid(p) for p,_,_ in tasks)
        quote["chars"]=sum({p:len(t) for p,t,_ in tasks if not valid(p)}.values())
    if any(linked(p) for p, _, _ in tasks):
        raise ValueError("Bộ nhớ đệm sách chứa liên kết.")
    return tasks, quote


def pauses(rows, settings):
    for i, row in enumerate(rows):
        yield 0 if i == len(rows)-1 else (
            float(settings["paragraph_pause"]) if row["pause"] == "paragraph" else
            float(settings["sentence_pause"]) if row["pause"] == "sentence" else
            min(.1, float(settings["sentence_pause"])) if row["pause"] == "phrase" else 0)


def join_audio(paths, rows, settings, output, title, job):
    """Merge one segment at a time; never store the entire book in RAM."""
    if len(paths) != len(rows) or not paths:
        raise ValueError("Thiếu đoạn đọc. Chưa xuất âm thanh.")
    infos = []
    for i, path in enumerate(paths, 1):
        job.check()
        if linked(path) or not valid(path):
            raise ValueError(f"Thiếu hoặc lỗi âm thanh đoạn {i}. Bấm Tiếp tục.")
        info = sf.info(str(path))
        if not 8000 <= info.samplerate <= 96000 or info.duration > 300:
            raise ValueError(f"Đoạn {i}: âm thanh không hợp lệ.")
        infos.append(info)
    sr = infos[0].samplerate
    gaps = list(pauses(rows, settings))
    sizes = [max(1,round(info.frames*sr/info.samplerate)) for info in infos]
    total = sum(sizes) + sum(round(g*sr) for g in gaps)
    expected_seconds = total/sr
    output = safe_dir(output)
    free(output, int(total*2 + (expected_seconds*32000 if settings["format"]=="mp3" else 0) + 1048576))
    with tempfile.TemporaryDirectory(prefix=".book-", dir=output) as tmp:
        tmp = Path(tmp)
        wav = tmp/"reading.wav"
        with sf.SoundFile(str(wav), mode="w", samplerate=sr, channels=1,
                          subtype="PCM_16", format="RF64" if total*2 >= 2**32-4096 else "WAV") as out:
            for i,(path, info, frames, gap) in enumerate(zip(paths,infos,sizes,gaps),1):
                job.check()
                audio, rate = sf.read(str(path), dtype="float32", always_2d=True)
                if rate != info.samplerate or len(audio) != info.frames:
                    raise ValueError(f"Đoạn {i} thay đổi trong khi ghép.")
                samples = np.nan_to_num(audio.mean(axis=1), nan=0.0, posinf=0.0, neginf=0.0)
                if rate != sr:
                    samples = np.interp(np.arange(frames)*rate/sr, np.arange(len(samples)), samples).astype("float32")
                out.write(np.clip(samples,-1,1))
                if gap:
                    out.write(np.zeros(round(gap*sr),dtype="float32"))
                job.report(.8+.16*i/len(paths), f"Ghép sách • {i}/{len(paths)} đoạn")
        if sf.info(str(wav)).frames != total:
            raise ValueError("Kiểm tra WAV không đạt. Giữ các đoạn đã đọc.")
        exported = wav
        if settings["format"] == "mp3":
            exported = tmp/"reading.mp3"
            job.phase = "Mã hóa sách MP3"
            job.run(["-i", wav, "-c:a", "libmp3lame", "-q:a", "3", exported],
                    seconds=expected_seconds, lo=.96, hi=.99)
            meta = json.loads(job.run(["-show_format","-show_streams","-of","json",exported], probe=True))
            audio = next((s for s in meta["streams"] if s["codec_type"]=="audio"),{})
            duration = float(meta["format"].get("duration") or 0)
            if audio.get("codec_name") != "mp3" or abs(duration-expected_seconds) > .2:
                raise ValueError("Kiểm tra MP3 không đạt. Giữ các đoạn đã đọc.")
        job.check()
        name = safe_name(title or "Sách")[:90].rstrip(" .")
        for i in range(1, 100001):
            target = output / (name + (f" ({i})" if i>1 else "") + "." + settings["format"])
            try:
                # Reserve without overwriting any previous result or input.
                with target.open("xb"):
                    pass
            except FileExistsError:
                continue
            try:
                exported.replace(target)
            except BaseException:
                target.unlink(missing_ok=True)
                raise
            from .local229 import remember
            remember(target)
            job.report(1, f"Đã xuất {target.name}")
            return target
    raise ValueError("Quá nhiều tên tệp trùng.")


def read_with_skips(tasks, rows, secret, job, stats, allowed):
    """Try the selected voice. Only unrecognised English can be omitted."""
    from .reader28 import generate_ordered
    from .video_reader import Cancelled
    optional=[r.get("lang")=="en" or bool(r.get("unknown_en")) for r in rows]
    retry=set()
    try:
        return generate_ordered(tasks,secret,job,stats,allowed,retry),[]
    except Cancelled:
        raise
    except (RuntimeError,ValueError) as error:
        job.check()
        if not any(optional):raise
        skipped=[]
        for i,((p,t,o),can_skip) in enumerate(zip(tasks,optional)):
            job.check()
            if valid(p):continue
            if o["backend"] in ("Google","Azure"):
                if not can_skip:raise
            else:
                try:
                    generate_ordered([tasks[i]],secret,job,stats,len(t),retry)
                except Cancelled:
                    raise
                except (ValueError,RuntimeError):
                    job.check()
                    if not can_skip:raise
            if not valid(p):
                if not can_skip:raise error
                skipped.append(i)
        return [p for p,_,_ in tasks],skipped


def synthesize(root, title, rows, settings, secret, job, stats, export_only=False):
    from .reader28 import generate_ordered as generate
    from .video_reader import Cancelled
    rows = [dict(r) for r in rows]
    settings = clean_options(settings)
    validate_segments(rows)
    validate_options(settings,rows)
    marker = run_path(root, rows, settings)
    report = job.report
    tasks = []
    try:
        save_run(marker, status="generating", total=len(rows), ready=0)
        job.report = lambda f,msg: report(.02*f,msg)
        tasks, quote = cached_tasks(root, rows, settings, job)
        if export_only and quote["ready"] != len(rows):
            raise ValueError("Chưa đủ đoạn đọc. Bấm Tạo giọng AI hoặc Tiếp tục.")
        save_run(marker, status="generating", total=len(rows), ready=quote["ready"])
        # Atomic WAVs are authoritative after a crash. Persist a compact count
        # periodically instead of walking all completed files on every update.
        from collections import Counter
        counts=Counter(p for p,_,_ in tasks)
        pending={p:n for p,n in counts.items() if not valid(p)}
        ready=len(rows)-sum(pending.values())
        previous=getattr(job,"created",None)
        last=time.monotonic()
        def checkpoint(path):
            nonlocal ready,last
            if previous:previous(path)
            ready+=pending.pop(path,0)
            if time.monotonic()-last>=2 or not pending:
                save_run(marker,status="generating",total=len(rows),ready=ready)
                last=time.monotonic()
        job.created=checkpoint
        job.report = lambda f,msg: report(.02+.77*f, "Đọc sách • "+msg)
        paths, skipped = ([p for p,_,_ in tasks],[]) if export_only else read_with_skips(tasks,rows,secret,job,stats,quote["chars"])
        missing=set(skipped)
        if len(missing)==len(rows):raise ValueError("Không đọc được đoạn nào. Kiểm tra giọng hoặc cập nhật từ điển.")
        details=[str(rows[i].get("unknown_en",i+1))+"\t"+rows[i]["text"] for i in skipped]
        kept=[(p,r) for i,(p,r) in enumerate(zip(paths,rows)) if i not in missing]
        paths,spoken=zip(*kept)
        job.check()
        save_run(marker, status="merging", total=len(rows), ready=len(rows))
        job.report = report
        result = join_audio(paths, spoken, settings, safe_dir(root), (title.strip() or "user")+"_read", job)
        if details:atomic(result.with_name(result.name+".skipped.txt"),"\n".join(details)+"\n")
        save_run(marker, status="complete", total=len(rows), ready=len(spoken), output=result.name,skipped=skipped)
        return result
    except BaseException as exc:
        job.report = report
        count = sum(valid(p) for p,_,_ in tasks) if tasks else 0
        try:
            save_run(marker, status="stopped" if isinstance(exc, Cancelled) else "error", total=len(rows), ready=count)
        except OSError:
            pass  # Valid WAVs still provide the true checkpoint.
        raise
    finally:
        if "previous" in locals():job.created=previous
        job.report = report

def edit_rows(rows, selected, merge):
    ids=sorted(set(selected))
    if not ids or ids[0]<0 or ids[-1]>=len(rows):raise ValueError("Chọn dòng trong bảng.")
    if not merge:
        remove=set(ids)
        return [r for i,r in enumerate(rows) if i not in remove]
    if len(ids)<2 or ids[-1]-ids[0]+1!=len(ids):raise ValueError("Chọn ít nhất hai dòng liên tiếp.")
    text=" ".join(rows[i]["text"].strip() for i in ids)
    if len(words(text))>MAX_WORDS:raise ValueError(f"Có {len(words(text))} chữ. Chọn ít dòng hơn để gộp tối đa 15 chữ.")
    langs={rows[i].get("lang","vi") for i in ids}
    merged=dict(text=text,pause=rows[ids[-1]]["pause"],lang=langs.pop() if len(langs)==1 else "auto")
    return rows[:ids[0]]+[merged]+rows[ids[-1]+1:]

def expand(rows):
    from .reader28 import language_parts
    result=[]
    for row in rows:
        if row.get("lang")!="auto":
            result.append(row)
            continue
        parts=list(language_parts(row["text"]))
        if not parts:raise ValueError("Kiểm tra dòng ghép VI/EN.")
        for i,(lang,text) in enumerate(parts):
            result.append(dict(lang=lang,text=text,pause=row["pause"] if i==len(parts)-1 else "chunk"))
    return result

def cleanable(root):
    root=Path(root)
    if linked(root) or not (root/PROJECT).is_file():return []
    for marker in safe_dir(root,"Runs").glob("*.json"):
        if linked(marker) or json.loads(marker.read_text("utf8")).get("status")!="complete":return []
    return [p for p in safe_dir(root,"Voices").glob("*.wav")
            if re.fullmatch(r"[a-f0-9]{64}\.wav",p.name) and not linked(p) and p.is_file()]

def cancel_run(marker):
    if linked(marker):raise ValueError("Mốc sách là liên kết.")
    marker.unlink(missing_ok=True)
    mirror=marker.parent.parent/"progress.json"
    if mirror.is_file() and not linked(mirror) and json.loads(mirror.read_text("utf8")).get("run")==marker.stem:
        atomic(mirror,json.dumps(dict(status="cancelled",updated=time.time())))
