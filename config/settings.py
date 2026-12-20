from pathlib import Path
import os, sys, hashlib, json, shutil

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
TITLE = "Vietnamese Subtitle AI Dubber Pro"
DATA = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share")) / "VietDubPro"
DATA.mkdir(parents=True, exist_ok=True)
MODELS = ROOT / "models"
VOICE = "vi_VN-vais1000-medium"


def digest(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def model(name):
    manifest = json.loads((MODELS / "model_manifest.json").read_text("utf8"))
    f = MODELS / name
    if not f.is_file():
        raise ValueError("Thiếu mô hình. Hãy cài lại bộ ngoại tuyến. " + name)
    with f.open("rb") as stream:
        if (
            hashlib.file_digest(stream, "sha256").hexdigest()
            != manifest["sha256"][name]
        ):
            raise ValueError("Mô hình bị lỗi. " + name)
    return f


def verify():
    for name in json.loads((MODELS / "model_manifest.json").read_text("utf8"))[
        "sha256"
    ]:
        model(name)
    return "Đã kiểm tra đủ mô hình OCR và giọng Việt."


def providers():
    import onnxruntime as ort

    ort.disable_telemetry_events()
    available = ort.get_available_providers()
    return [
        x
        for x in (
            "CUDAExecutionProvider",
            "DmlExecutionProvider",
            "CPUExecutionProvider",
        )
        if x in available
    ]


def free(folder, amount):
    folder.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(folder).free < amount:
        raise OSError("Không đủ dung lượng trống trên ổ đĩa.")
