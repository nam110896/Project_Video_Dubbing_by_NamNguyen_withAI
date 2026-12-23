import soundfile as sf, numpy as np
from .audio_sync import timeline


def envelope(rows, offset, duration, opt, path, job, channels=2):
    # Smooth transitions around the union of all active dialogue intervals.
    spans = []
    for a, b in sorted((r["start"] - offset, r["end"] - offset) for r in rows):
        if spans and a <= spans[-1][1] + 0.08:
            spans[-1] = (spans[-1][0], max(spans[-1][1], b))
        else:
            spans.append((a, b))
    times, levels = [], []
    for a, b in spans:
        times.extend([a - 0.04, a, b, b + 0.04])
        levels.extend([opt["music"], opt["dialog"], opt["dialog"], opt["music"]])
    sr = 44100
    times = np.asarray(times)
    levels = np.asarray(levels)
    frames = round(duration * sr)
    with sf.SoundFile(
        str(path), "w", samplerate=sr, channels=channels, subtype="FLOAT", format="RF64"
    ) as stream:
        for pos in range(0, frames, 65536):
            job.check()
            x = np.arange(pos, min(pos + 65536, frames)) / sr
            y = np.interp(x, times, levels)
            stream.write(np.column_stack((y,) * channels))


def resolve_mix(opt, job):
    """Check the optional model once per mix, without modifying saved settings."""
    if opt["mode"] not in (2, 4):
        return opt
    from .separate import MODEL, check_mdx
    try:
        check_mdx(MODEL)
    except (OSError, ValueError):
        job.mix_notice = "Inst HQ 3 chưa sẵn sàng • Đã dùng Basic với mức âm gốc đã lưu"
        job.report(0, job.mix_notice)
        return dict(opt, mode=3)
    return opt


def mix(video, rows, paths, opt, folder, dest, job, offset=0, preview=False, mp4=False):
    from .performance18 import boundary
    boundary()
    opt = resolve_mix(opt, job)
    if opt["mode"] == 3:
        opt = dict(opt, mode=1, dialog=1, music=1)
    elif opt["mode"] == 4:
        opt = dict(opt, mode=2, original=1)
    duration = video["duration"] - offset
    if preview:
        duration = min(duration, 15)
    voice = folder / "speech.wav"
    if opt.get("track"):
        cmd = ["-ss", offset, "-t", duration, "-i", opt["track"]]
    else:
        timeline(rows, paths, duration, voice, job, opt["low"], opt["high"], offset, preview)
        if hasattr(job, "narration") and not preview:
            from .narration import archive
            archive(job, rows, voice, duration)
        cmd = ["-i", voice]
    if mp4 and opt.get("quick_mp4") and not preview and not offset:
        from .quick24 import cached_mix
        return cached_mix(video, opt.get("track") or voice, opt, folder, job)
    pad = f"apad=whole_dur={duration},atrim=duration={duration}," if mp4 and opt.get("quick_mp4") and opt.get("track") else ""
    graph = f"[0:a]{pad}volume={opt['voice']},aformat=channel_layouts=stereo[vo];"
    last = "[vo]"
    shared = False
    if (
        video["audio"]
        and opt["mode"]
        and opt["original"]
        and (opt["dialog"] or opt["music"])
    ):
        original = ["-ss", offset, "-t", duration, "-i", video["path"]]
        if opt["mode"] == 2:
            from .separate import isolate

            src = folder / "original.wav"
            bg = folder / "background.wav"
            job.run(
                original
                + ["-map", "0:a:0", "-ar", 44100, "-ac", 2, "-rf64", "auto", src]
            )
            isolate(src, bg, job)
            cmd += ["-i", src, "-i", bg]
            graph += f"[1:a:0]volume={opt['original'] * opt['dialog']}[a];[2:a]volume={opt['original'] * (opt['music'] - opt['dialog'])}[b];[vo][a][b]amix=inputs=3:duration=first:normalize=0[m];"
        else:
            shared = mp4 and not opt["normalize"]
            cmd += ["-i", video["path"]] if shared else original
            if opt["dialog"] != opt["music"]:
                gainfile = folder / "gain.wav"
                envelope(rows, offset, duration, opt, gainfile, job, channels=1)
                cmd += ["-i", gainfile]
                graph += f"[1:a:0]aformat=channel_layouts=stereo,aresample=44100,volume={opt['original']}[src];[2:a]pan=stereo|c0=c0|c1=c0[gain];[src][gain]amultiply[a];"
            else:
                graph += f"[1:a:0]volume={opt['original'] * opt['music']}[a];"
            graph += "[vo][a]amix=inputs=2:duration=first:normalize=0[m];"
        last = "[m]"
    fade = min(opt["fade"], duration / 2)
    graph += (
        last + f"afade=t=in:d={fade},afade=t=out:st={duration - fade}:d={fade}[out]"
        if fade
        else last + "anull[out]"
    )
    limit = "alimiter=limit=0.96:level=0:latency=1,aformat=sample_fmts=s16"
    if not opt["normalize"]:
        # Keep the 44.1 kHz limiter in the output graph instead of writing a mix file.
        graph += ";[out]aresample=44100," + limit + "[finished]"
        if mp4:
            return cmd, graph, 1 if shared else None
        job.run(
            cmd
            + [
                "-filter_complex_threads",
                "1",
                "-filter_complex",
                graph,
                "-map",
                "[finished]",
                "-ar",
                44100,
                "-rf64",
                "auto",
                dest,
            ],
            seconds=duration,
            lo=0.6,
            hi=0.8,
        )
        return
    raw = folder / "mix.wav"
    job.run(
        cmd
        + [
            "-filter_complex_threads",
            "1",
            "-filter_complex",
            graph,
            "-map",
            "[out]",
            "-ar",
            44100,
            "-c:a",
            "pcm_f32le",
            "-rf64",
            "auto",
            raw,
        ],
        seconds=duration,
        lo=0.6,
        hi=0.72,
    )
    job.report(0.72, "Đo đỉnh âm thanh")
    peak = 0
    for block in sf.blocks(str(raw), blocksize=65536, dtype="float32"):
        job.check()
        peak = max(peak, float(np.max(np.abs(block))))
    gain = min(3, 0.95 / max(0.001, peak))
    if mp4:
        return ["-i", raw], f"[0:a]volume={gain},{limit}[finished]", None
    job.run(
        [
            "-i",
            raw,
            "-af",
            f"volume={gain},alimiter=limit=0.96:level=0:latency=1",
            "-ar",
            44100,
            "-rf64",
            "auto",
            dest,
        ],
        seconds=duration,
        lo=0.72,
        hi=0.8,
    )
