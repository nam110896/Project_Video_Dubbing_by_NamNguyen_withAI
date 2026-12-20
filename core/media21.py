"""Bounded-memory encoding, validation and joining."""

from pathlib import Path
from fractions import Fraction
import json, tempfile, os
import soundfile as sf, numpy as np
from .subtitle_manager import validate
from .video_reader import probe
from .video_exporter import check_name
from .export_names import publish_mp4
from .audio_mixer import mix


def inspect(path, j):
    if not Path(path).is_file():
        raise ValueError("Không tìm thấy video • " + str(path))
    info = probe(path, j)
    streams = json.loads(
        j.run(["-show_streams", "-show_data_hash", "sha256", "-of", "json", path], True)
    )["streams"]
    info["sig"] = [
        tuple(
            s.get(k)
            for k in "codec_type codec_name profile level width height pix_fmt avg_frame_rate time_base sample_rate channels channel_layout sample_aspect_ratio extradata_hash".split()
        )
        for s in streams
        if s["codec_type"] in ("video", "audio")
    ]
    info["pix"] = next(s.get("pix_fmt") for s in streams if s["index"] == info["index"])
    return info


def verify(path, d, j, tol=0.35):
    j.check()
    j.phase = "Kiểm tra giải mã và thời lượng"
    j.report(0.95, j.phase)
    data = json.loads(j.run(["-show_streams", "-of", "json", path], True))["streams"]
    video = next((x for x in data if x["codec_type"] == "video"), None)
    audio = next((x for x in data if x["codec_type"] == "audio"), None)
    if (
        not audio
        or not video
        or any(abs(float(x.get("duration", 0)) - d) > tol for x in [audio, video])
        or abs(float(audio.get("start_time", 0)) - float(video.get("start_time", 0)))
        > 0.12
    ):
        raise ValueError("Sai thời lượng, thiếu luồng hoặc lệch đầu âm thanh.")
    j.run(
        ["-xerror", "-i", path, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"],
        seconds=d,
        lo=0.95,
        hi=1,
    )
    j.check()


def output(tmp, dest):
    dest = Path(dest)
    for k in range(10000):
        p = dest if not k else dest.with_name(f"{dest.stem} ({k}).mp4")
        try:
            os.link(tmp, p)
            return p
        except FileExistsError:
            continue
        except OSError:
            if os.name != "nt":
                raise
            try:
                os.rename(tmp, p)
                return p
            except FileExistsError:
                continue
    raise ValueError("Chọn tên khác.")


def encoding(v, c):
    w, h = v["width"], v["height"]
    if v.get("rotation", 0) % 180:
        w, h = h, w
    if c["resolution"] != "Gốc":
        w, h = map(int, c["resolution"].split("x"))
    w += w % 2
    h += h % 2
    fps = (
        c["fps"]
        if c["fps"] != "Gốc"
        else str(Fraction(v["fps"]).limit_denominator(1001))
    )
    if c["codec"] not in ("libx264", "h264_nvenc", "h264_qsv", "h264_amf"):
        raise ValueError("Encoder không hợp lệ")
    vf = f"scale=trunc(iw*sar/2)*2:ih,setsar=1,scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p"
    return [
        "-vf",
        vf,
        "-c:v",
        c["codec"],
        "-b:v",
        str(c["video"]) + "k",
        "-c:a",
        "aac",
        "-ar",
        48000,
        "-ac",
        2,
        "-b:a",
        str(c["audio"]) + "k",
    ]


def encode(j, args, c, d, lo, hi):
    try:
        j.run(args, seconds=d, lo=lo, hi=hi)
    except ValueError:
        if c["codec"] == "libx264":
            raise
        j.check()
        j.phase = "Không chạy được GPU • chuyển CPU"
        args[args.index("-c:v") + 1] = "libx264"
        j.run(args, seconds=d, lo=lo, hi=hi)


def merge(paths, dest, c, fast, j):
    if len(paths) < 2:
        raise ValueError("Chọn ít nhất 2 video.")
    videos = [inspect(x, j) for x in paths]
    v = videos[0]
    compatible = all(
        x["sig"] == v["sig"]
        and x["rotation"] == v["rotation"]
        and len(x["sig"]) == 2
        and x["codec"] == "h264"
        and x["pix"] == "yuv420p"
        and x["audio"] == "aac"
        for x in videos
    )
    if fast and not compatible:
        raise ValueError("Các luồng không tương thích. Chọn Compatible Merge.")
    total = sum(x["duration"] for x in videos)
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        work = Path(td)
        lines = ["ffconcat version 1.0"]
        for i, x in enumerate(videos):
            j.check()
            path = Path(x["path"])
            if not fast:
                j.phase = f"Chuẩn hóa {i + 1}/{len(paths)}"
                args = ["-i", path]
                if not x["audio"]:
                    args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
                path = work / f"{i}.mp4"
                args += (
                    [
                        "-map",
                        f"0:{x['index']}",
                        "-map",
                        "0:a:0" if x["audio"] else "1:a:0",
                        "-af",
                        "aresample=async=1:first_pts=0,apad",
                        "-t",
                        x["duration"],
                    ]
                    + encoding(v, c)
                    + [path]
                )
                encode(
                    j,
                    args,
                    c,
                    x["duration"],
                    0.84 * i / len(paths),
                    0.84 * (i + 1) / len(paths),
                )
            if any(ch in str(path) for ch in "\r\n"):
                raise ValueError("Tên video chứa xuống dòng")
            lines.append("file '" + path.as_posix().replace("'", "'\\''") + "'")
            lines.append(f"duration {x['duration']:.6f}")
        playlist = work / "list.ffconcat"
        playlist.write_text("\n".join(lines) + "\n", encoding="utf8")
        tmp = work / "joined.mp4"
        j.phase = "Ghép video"
        j.run(
            [
                "-f",
                "concat",
                "-safe",
                0,
                "-i",
                playlist,
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                tmp,
            ],
            seconds=total,
            lo=0 if fast else 0.84,
            hi=0.95,
        )
        verify(tmp, total, j)
        return output(tmp, dest)


def audit(rows, v):
    validate(rows, v["duration"])
    from .no_ids import index_rows

    index_rows(rows)
    end = 0
    for r in rows:
        a, b = (
            r.get("anchor", [r["start"], r["end"]])
            if r.get("pace")
            else (r["start"], r["end"])
        )
        if a < end - 0.0005:
            raise ValueError(f"Kiểm tra thứ tự, chồng lấn hoặc thời lượng • {r['id']}")
        if r.get("review") and r["status"] != "approved":
            raise ValueError(f"Duyệt ID {r['id']} trước khi xuất.")

        end = b


def render(v, rows, paths, opt, c, dest, j):
    audit(rows, v)
    d = v["duration"]
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        work = Path(td)
        wav = work / "master.wav"
        tmp = work / "dub.mp4"
        j.phase = (
            "Đồng bộ • Tách nguồn MDX và trộn"
            if opt["mode"] in (2, 4) and not opt.get("quick_mp4")
            else "Đồng bộ và trộn âm"
        )
        j.report(0.3, j.phase)
        from .auto_timing import align
        from .finishing import extended_video

        report = j.report
        try:
            j.report = lambda f, msg: report(0.30 + 0.02 * f, msg)
            rows, paths = align(rows, paths, d, opt, j)
        finally:
            j.report = report
        if opt.get("quick_mp4"):
            from .video_exporter import export
            try:
                j.report=lambda f,msg:report(.32+.68*f,msg)
                return export(v,rows,paths,opt,dest.parent,dest.stem,j), None
            finally:
                j.report=report
        v = extended_video(v, rows)
        extra = v["duration"] - d
        d = v["duration"]
        j.report(0.32, j.phase)
        mix(v, rows, paths, opt, work, wav, j)
        if opt["loud"]:
            out = work / "loud.wav"
            j.run(
                [
                    "-i",
                    wav,
                    "-af",
                    "loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.95:level=0:latency=1",
                    "-rf64",
                    "auto",
                    out,
                ]
            )
            wav = out
        peak = 0
        for block in sf.blocks(str(wav), blocksize=65536, dtype="float32"):
            j.check()
            peak = max(peak, float(np.abs(block).max()))
        j.phase = "Mã hóa MP4"
        args = [
            "-i",
            v["path"],
            "-i",
            wav,
            "-map",
            f"0:{v['index']}",
            "-map",
            "1:a:0",
        ] + encoding(v, c)
        if opt.get("delogo") and v.get("masks"):
            from .watermark import export_filter

            k = args.index("-vf") + 1
            args[k] = export_filter(v) + args[k]
        if extra > 0:
            args[
                args.index("-vf") + 1
            ] += f",tpad=stop_mode=clone:stop_duration={extra+1},trim=duration={d}"
        from .parts15 import segments
        parts=segments(v,args[args.index("-vf"):args.index("-c:a")],j,work,.80,.92)
        if parts:
            args=parts+["-i",wav,"-map","0:v:0","-map","1:a:0","-c:v","copy"]+args[args.index("-c:a"):]
            j.phase="Ghép các đoạn hình và âm thanh"
        encode(j, args + ["-movflags", "+faststart", tmp], c, d, .92 if parts else .80, .95)
        verify(tmp, d, j)
        return publish_mp4(tmp, rows, dest.parent, dest.stem, j), peak
