from config.settings import DATA, digest
from .pronunciation import rules,clean
import soundfile as sf


def valid(p):
    try:
        if not p.is_file():
            return False
        with p.open("rb") as stream:
            header = stream.read(12)
            if (
                header[:4] == b"RIFF"
                and int.from_bytes(header[4:8], "little") + 8 > p.stat().st_size
            ):
                return False
            stream.seek(0)
            return sf.info(stream).frames > 0
    except Exception:
        return False


def spoken(p, text):
    """valid() plus: text with letters or digits must not come back as pure silence."""
    if not valid(p):
        return False
    if not any(c.isalnum() for c in text):
        return True
    return any(block.any() for block in sf.blocks(str(p), blocksize=65536))


def plan(rows, cfg, folder=DATA / "voices", *, job=None):
    folder.mkdir(parents=True, exist_ok=True)
    tasks = []
    unique = set()
    count = total = 0
    seen = {}
    ready = 0
    pattern, replace = rules(cfg["dict"])
    for i, r in enumerate(rows):
        if job is not None:
            job.check()
            if i % 50 == 0:
                job.report(
                    (i + 1) / len(rows), f"Kiểm tra giọng đã lưu • {i+1}/{len(rows)}"
                )
        text = clean(r["text"]) if cfg.get("native_en") else pattern.sub(replace,clean(r["text"]))
        name = cfg["voices"].get(r["speaker"]) or cfg["voices"]["A"]
        if not name:
            raise ValueError("Chọn giọng đọc.")
        opts = dict(
            voice=name, backend=cfg["backend"], rate=cfg["rate"], pitch=cfg["pitch"]
        )
        if cfg["backend"] == "VieNeu-TTS" and cfg.get("nano_steps", 16) == 8:
            opts["nano_steps"] = 8
        if cfg["backend"] == "Local API":
            if not cfg.get("local_model"):
                raise ValueError("Nhập tên model TTS nội bộ.")
            opts["model"] = cfg["local_model"]
        p = folder / (digest([text, opts]) + ".wav")
        backend = cfg["backend"]
        key = {"VieNeu-TTS": "nano_workers", "Edge TTS": "edge_workers"}.get(
            backend, "workers"
        )
        n = cfg.get("worker_counts", {}).get(backend, cfg.get(key, 1))
        opts[key] = max(1, min(10, int(n)))
        tasks.append((p, text, opts))
        total += len(text)
        if p not in seen:
            seen[p] = valid(p)
        ready += int(seen[p])
        if p not in unique and not seen[p]:
            count += len(text)
            unique.add(p)
    return tasks, dict(
        ready=ready,
        chars=count,
        cached=total - count,
        requests=len(unique),
        usd=count * cfg["price"] / 1e6,
    )
