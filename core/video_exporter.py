import tempfile, re
from pathlib import Path
from config.settings import free
from .audio_mixer import mix
from .subtitle_manager import validate
from .video_reader import probe
from .export_names import publish_mp4, safe_name


def bytes_per_second(opt, kind):
    """Temporary and output audio for one second of film (24 kHz speech, 44.1 kHz mix)."""
    stereo16, stereo32 = 176400, 352800
    separated = opt["mode"] in (2, 4)
    total = 96000  # speech.wav
    if separated:
        total += stereo16 + stereo32  # original.wav + background.wav
    elif opt["mode"] == 1 and opt.get("original") and opt.get("dialog") != opt.get("music"):
        total += stereo32 // 2  # gain.wav (mono)
    if opt.get("normalize"):
        total += stereo32  # mix.wav
    if kind == "mp3":
        total += stereo16 + 24000  # wav + mp3
    return max(1000000 if separated else 700000, total * 11 // 10)


def export(video, rows, paths, opt, output, name, job, kind="mp4", project=None):
    quick = kind=="mp4" and opt.get("quick_mp4",False)
    if getattr(job,"standalone_track",False):
        if not quick or rows or paths or not opt.get("track") or Path(opt["track"])!=job.track:
            raise ValueError("Ghép trực tiếp cần MP4 Nhanh và đúng bản đọc đã kiểm tra.")
    else:
        validate(rows, video["duration"])
    if quick:
        # A per-export snapshot keeps the user's normal mix intact.
        from .quick24 import original_percent

        percent = original_percent(opt)
        opt = dict(opt, mode=1, voice=1.0, original=percent / 100, dialog=1.0, music=1.0,
                   normalize=False, fade=0, loud=False, quality=0, quick_original_pct=percent)
        job.report(0, f"MP4 nhanh • Âm gốc {percent}% + Lồng tiếng 100%")
    name = check_name(name, kind)
    from .finishing import extended_video

    video = extended_video(video, rows)
    d = video["duration"]
    extra = d - video.get("source_duration", d)
    parent = Path(output)
    free(
        parent,
        d * (160000 if quick else bytes_per_second(opt, kind))
        + (video["size"] if kind == "mp4" else 0),
    )
    with tempfile.TemporaryDirectory(dir=parent, prefix=".dub-") as tmp:
        work = Path(tmp)
        group = work / "files"
        group.mkdir()
        wav = (work if kind == "mp3" else group) / (name + "_dubbed_audio.wav")
        audio = mix(video, rows, paths, opt, work, wav, job, mp4=kind == "mp4")
        if kind == "mp3":
            job.run(
                [
                    "-i",
                    wav,
                    "-c:a",
                    "libmp3lame",
                    "-b:a",
                    "192k",
                    group / (name + "_dubbed_audio.mp3"),
                ],
                seconds=d,
                lo=0.8,
            )
        if kind == "mp4":
            target = group / (name + "_vietnamese_dubbed.mp4")
            quality = opt["quality"]
            fast = opt.get("fast_export", False)
            inputs, graph, index = audio
            if index is None:
                index = inputs.count("-i")
                inputs += ["-i", video["path"]]
            from .watermark import export_filter

            effect = export_filter(video) if opt.get("delogo") else ""
            # For MP4 sources we can keep the original compatible video stream.
            passthrough = video["codec"] == "h264" or (
                quick and video["codec"] in ("hevc", "av1")
                and Path(video["path"]).suffix.lower() == ".mp4"
            )
            copy_picture = passthrough and quality == 0 and not extra and not effect
            expected_codec = video["codec"] if copy_picture else "h264"
            codec = (
                ["-c:v", "copy"]
                if copy_picture
                else [
                    "-vf",
                    effect
                    + "pad=ceil(iw/2)*2:ceil(ih/2)*2"
                    + (
                        f",tpad=stop_mode=clone:stop_duration={extra + 1},trim=duration={d}"
                        if extra
                        else ""
                    ),
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast" if fast or quick else "medium",
                    "-crf",
                    quality or 18,
                    "-pix_fmt",
                    "yuv420p",
                    "-fps_mode",
                    "passthrough",
                ]
            )
            from .parts15 import segments
            lo = .84 if graph is None else 0.74 if opt["normalize"] else 0.6
            parts = segments(video,codec,job,work,lo,.93)
            stream=video["index"]
            if parts:
                index=inputs.count("-i")
                inputs+=parts
                stream=0
                codec=["-c:v","copy"]
                lo=.93
            job.phase = (
                "Ghép AAC • Hình " + expected_codec.upper()
                if codec[1] == "copy"
                else "Mã hóa lại H.264 và ghép AAC"
            )
            job.report(lo, job.phase)
            job.run(
                [
                    "-filter_complex_threads",
                    "1",
                    *inputs,
                    *([] if graph is None else ["-filter_complex", graph]),
                    "-map",
                    f"{index}:{stream}",
                    "-map",
                    "0:a:0" if graph is None else "[finished]",
                    *codec,
                    *(["-c:a", "copy", "-bsf:a", "aac_adtstoasc"] if graph is None else [
                    "-ar",
                    24000 if fast else 44100,
                    "-c:a",
                    "aac",
                    "-b:a",
                    "128k" if fast else "192k",
                    "-movflags",
                    "+faststart"]),
                    target,
                ],
                seconds=d,
                lo=lo,
                hi=0.99,
            )
            job.phase = "Xử lý âm thanh và video"
            job.report(0.99, "Kiểm tra MP4")
            result = probe(target, job)
            if (
                result["codec"] != expected_codec
                or result["audio"] != "aac"
                or abs(result["duration"] - d) > 0.3
            ):
                raise ValueError("Kiểm tra đầu ra thất bại.")
            job.check()
            final = publish_mp4(target, rows, parent, name, job)
            job.report(1, "Hoàn tất")
            return final
        job.check()
        k = 1
        while True:
            final = parent / (name + "_dub" + (f" ({k})" if k > 1 else ""))
            if not final.exists():
                try:
                    group.rename(final)
                    break
                except FileExistsError:
                    pass
            k += 1
        job.report(1, "Hoàn tất")
        return final


def check_name(name, kind):
    if kind == "mp4" and name.lower().endswith(".mp4"):
        name = name[:-4]
    if not name.strip(" .") or re.search(r'[<>:"/\\|?*\x00-\x1f]|[ .]$', name):
        raise ValueError("Tên tệp không hợp lệ.")
    return safe_name(name)
