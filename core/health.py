"""Cheap startup check: are the installed files there? No hashing, no network."""
import json
import os
import shutil
from config.settings import ROOT

NANO = ("text_encoder.onnx", "duration_predictor.onnx", "vector_estimator.onnx",
        "codec_decoder.onnx", "config.json", "constants.npz")


def missing(root=ROOT):
    gone = []
    for tool in ("ffmpeg", "ffprobe"):
        found = (root / "bin" / (tool + ".exe")).is_file() if os.name == "nt" else shutil.which(tool)
        if not found:
            gone.append(tool)
    models = root / "models"
    try:
        names = json.loads((models / "model_manifest.json").read_text("utf8"))["sha256"]
    except (OSError, ValueError, KeyError, TypeError):
        gone.append("models/model_manifest.json")
        names = {}
    wanted = [*names, *("nano/" + n for n in NANO)]
    gone += ["models/" + n for n in wanted if not (models / n).is_file()]
    return gone


def warning(root=ROOT):
    gone = missing(root)
    if not gone:
        return ""
    more = f" và {len(gone) - 3} tệp khác" if len(gone) > 3 else ""
    return "Thiếu " + ", ".join(gone[:3]) + more + " • Cài lại bản đầy đủ (Full Setup)."
