"""The updater copies an explicit file list, so a new module left out of it breaks installed apps."""
import json
from pathlib import Path

from core.properties17 import VERSION

ROOT = Path(__file__).resolve().parents[1]


def test_updater_ships_every_module_added_since_3_1_8():
    old = set(json.loads((ROOT / "tests/baseline_modules.json").read_text(encoding="utf-8")))
    script = (ROOT / f"packaging/Update_{VERSION}.nsi").read_text(encoding="utf-8-sig")
    new = [
        path.relative_to(ROOT).as_posix()
        for folder in ("app", "core", "tts")
        for path in (ROOT / folder).rglob("*.py")
        if path.relative_to(ROOT).as_posix() not in old
    ]
    missing = [name for name in new if 'File "..\\' + name.replace("/", "\\") + '"' not in script]
    assert not missing, f"Add to the updater: {missing}"
