"""Facts behind the pip-audit settings in .github/workflows."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def test_pillow_exception_still_holds():
    # CVE-2026-137940 needs ImageMath and has no fixed Pillow yet. The app never calls it.
    used = [p.relative_to(ROOT).as_posix() for folder in ("app", "core", "tts", "config", "vieneu", "vieneu_utils")
            for p in (ROOT / folder).rglob("*.py") if "ImageMath" in p.read_text("utf-8-sig")]
    assert not used


def test_sentencepiece_has_the_fix():
    found = re.search(r"^sentencepiece==([\d.]+)$", (ROOT / "requirements.txt").read_text("utf-8-sig"), re.M)
    assert tuple(map(int, found[1].split("."))) >= (0, 2, 1)  # PYSEC-2026-1909
