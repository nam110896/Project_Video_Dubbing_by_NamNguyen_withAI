"""Prepare only offline resources from a verified installer or installed app."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packaging"))
from assemble_full import extract, hashfile, tool


def copy_runtime(internal: Path, output: Path):
    manifest = internal / "models" / "model_manifest.json"
    required = [internal / "bin" / name for name in ("ffmpeg.exe", "ffprobe.exe")]
    required.append(manifest)
    for path in required:
        if not path.is_file():
            raise SystemExit(f"Missing runtime resource: {path}")
    for name, expected in json.loads(manifest.read_text(encoding="utf-8"))["sha256"].items():
        path = internal / "models" / name
        if not path.is_file() or hashfile(path) != expected:
            raise SystemExit(f"Model checksum mismatch: {name}")
    for name in ("bin", "models", "notices"):
        source = internal / name
        if source.is_dir():
            target = output / name
            if source.resolve() == target.resolve():
                continue
            shutil.copytree(source, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print(f"Verified models and copied offline resources into {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--installer", type=Path, help="Full Setup EXE, not the small update")
    group.add_argument("--installed-app", type=Path, help="Existing app folder containing _internal")
    parser.add_argument("--sha256", help="Expected Full Setup SHA256 (required with --installer)")
    parser.add_argument("--seven", help="7-Zip executable path, if not on PATH")
    parser.add_argument("--output", type=Path, default=ROOT, help="Resource destination, defaults to repo root")
    args = parser.parse_args()
    output = args.output.resolve()
    if args.installed_app:
        copy_runtime(args.installed_app.resolve() / "_internal", output)
        return
    installer = args.installer.resolve()
    if not args.sha256 or not installer.is_file() or hashfile(installer) != args.sha256.lower():
        parser.error("Full Setup SHA256 does not match. Obtain the checksum from the release manifest.")
    seven = args.seven or tool("7z", "7zz")
    with tempfile.TemporaryDirectory(prefix="vietdub-runtime-") as tmp:
        stage = Path(tmp)
        extract(seven, installer, stage)
        copy_runtime(stage / "_internal", output)


if __name__ == "__main__":
    main()
