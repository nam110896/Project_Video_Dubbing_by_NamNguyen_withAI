"""Reassemble the verified 2.2.25 Windows package from the original installers."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def hashfile(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def tool(*names):
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("Install the required tool: " + " or ".join(names))

def extract(seven, archive, dest):
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.run([seven, "x", "-y", "-o" + str(dest), str(archive)], check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline_dir", type=Path,
                        help="Folder containing the two 2.2.3 parts and 2.2.6 update")
    parser.add_argument("--seven", help="Path to 7-Zip CLI")
    parser.add_argument("--makensis", help="Path to NSIS compiler")
    args = parser.parse_args()
    seven = args.seven or tool("7zz", "7z")
    maker = args.makensis or tool("makensis")
    baseline = args.baseline_dir.resolve()
    update = ROOT / "releases/v2.2.25/VietnameseSubtitleAIDubberPro_Update_2.2.25.exe"
    manifest = json.loads((ROOT / "packaging/baseline_2.2.25.json").read_text())
    for name, record in manifest.items():
        p = update if name == update.name else baseline / name
        if not p.is_file() or p.stat().st_size != record["bytes"] or hashfile(p) != record["sha256"]:
            raise SystemExit("Missing or incorrect release asset: " + str(p))
    work = ROOT / ".work"
    work.mkdir(exist_ok=True)
    runtime = work / "full-runtime"
    if runtime.exists():
        raise SystemExit("Use a clean checkout or rename the existing .work/full-runtime folder.")
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp = Path(tmp)
        extract(seven, baseline / "VietnameseSubtitleAIDubberPro_Full_Setup_2.2.3.7z.001", tmp/"base")
        extract(seven, tmp/"base/VietnameseSubtitleAIDubberPro_Full_Setup_2.2.3.exe", tmp/"installed")
        for n, pkg in enumerate([baseline/"VietnameseSubtitleAIDubberPro_Update_2.2.6.exe", update]):
            overlay = tmp/f"overlay{n}"
            extract(seven, pkg, overlay)
            shutil.copytree(overlay/"_internal", tmp/"installed/_internal", dirs_exist_ok=True)
        installed = tmp/"installed"
        internal = installed/"_internal"
        for name in ("app","core","config","tts","vieneu","vieneu_utils","assets"):
            shutil.copytree(ROOT/name, internal/name, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        models = internal/"models"
        for name, expected in json.loads((models/"model_manifest.json").read_text())["sha256"].items():
            if hashfile(models/name) != expected:
                raise SystemExit("Model checksum mismatch: "+name)
        installed.rename(runtime)
    (ROOT/"dist").mkdir(exist_ok=True)
    subprocess.run([maker, str(ROOT/"packaging/Full_2.2.25.nsi")], cwd=ROOT, check=True)
    print("Built", ROOT/"dist/VietnameseSubtitleAIDubberPro_Full_Setup_2.2.25.exe")

if __name__ == "__main__":
    main()
