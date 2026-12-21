"""Build a standalone Full Setup from a verified previous Full Setup.

Use only for releases whose bundled runtime and models have not changed.
The previous installer is read, never modified or executed.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from assemble_full import ROOT, hashfile, tool, extract


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path, help="Previous standalone Full Setup EXE")
    p.add_argument("--base-sha256", required=True, help="SHA256 from the previous release manifest")
    p.add_argument("--seven", help="Path to 7-Zip CLI")
    p.add_argument("--makensis", help="Path to NSIS compiler")
    p.add_argument("--check-only", action="store_true", help="Validate the base without building")
    args = p.parse_args()
    base = args.base.resolve()
    if not re.fullmatch(r"[0-9a-fA-F]{64}", args.base_sha256):
        p.error("Expected a 64-character SHA256.")
    if not base.is_file() or hashfile(base) != args.base_sha256.lower():
        raise SystemExit("Full Setup SHA256 does not match the manifest.")
    version = re.search(r'^VERSION = "([0-9]+\.[0-9]+\.[0-9]+)"',
                        (ROOT/"core/properties17.py").read_text(), re.M).group(1)
    script = ROOT / "packaging" / f"Full_{version}.nsi"
    if not script.is_file() or 'RUNTIME_ROOT' not in script.read_text():
        raise SystemExit("Missing release NSIS template with RUNTIME_ROOT.")
    target = ROOT / "dist" / f"VietnameseSubtitleAIDubberPro_Full_Setup_{version}.exe"
    print(f"Verified base: {base.name} -> {target.name}", flush=True)
    if args.check_only:
        return
    if target.exists():
        raise SystemExit("Target exists; move it before rebuilding.")
    seven = args.seven or tool("7zz", "7z")
    maker = args.makensis or tool("makensis")
    (ROOT/".work").mkdir(exist_ok=True)
    target.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="full-release-", dir=ROOT/".work") as tmp:
        stage = Path(tmp)/"runtime"
        extract(seven, base, stage)
        internal = stage/"_internal"
        if not (internal/"bin"/"ffmpeg.exe").is_file():
            raise SystemExit("Incomplete base installer (missing FFmpeg).")
        if not (stage/"VietnameseSubtitleAIDubberPro.exe").is_file():
            raise SystemExit("Incomplete base installer (missing app executable).")
        for name in ("app", "core", "config", "tts", "vieneu", "vieneu_utils", "assets"):
            shutil.copytree(ROOT/name, internal/name, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for retired in ("link28.py","drive229.py"):
            (internal/"core"/retired).unlink(missing_ok=True)
        models = internal/"models"
        for filename, expected in json.loads((models/"model_manifest.json").read_text())["sha256"].items():
            if hashfile(models/filename) != expected:
                raise SystemExit("Model checksum mismatch: " + filename)
        arg = ("/D" if os.name == "nt" else "-D") + "RUNTIME_ROOT=" + str(stage)
        subprocess.run([maker, arg, str(script)], cwd=ROOT, check=True)
        checked = Path(tmp)/"verify"
        extract(seven, target, checked)
        files = [Path("VietnameseSubtitleAIDubberPro.exe")] + [
            f.relative_to(stage) for f in internal.rglob("*") if f.is_file()]
        for f in files:
            if not (checked/f).is_file() or hashfile(checked/f) != hashfile(stage/f):
                raise SystemExit("Packaged file checksum mismatch: " + str(f))
        print(f"Verified {len(files)} payload files.")
    manifest = target.with_suffix(".sha256.txt")
    manifest.write_text(f"{hashfile(target)}  {target.name}\n", encoding="ascii")
    print(f"Built {target}\nChecksum: {manifest}")


if __name__ == "__main__":
    main()
