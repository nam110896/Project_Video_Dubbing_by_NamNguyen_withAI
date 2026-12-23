import json
from types import SimpleNamespace

from app.workspace import Workspace
from core import feedback14, health
from tts import multi


def test_missing_files_are_named(tmp_path):
    assert "models/model_manifest.json" in health.missing(tmp_path)
    models = tmp_path / "models"
    (models / "nano").mkdir(parents=True)
    (models / "model_manifest.json").write_text(json.dumps(dict(sha256={"a.onnx": "x"})))
    for name in health.NANO:
        (models / "nano" / name).write_text("x")
    assert [n for n in health.missing(tmp_path) if n.startswith("models/")] == ["models/a.onnx"]
    assert "Full Setup" in health.warning(tmp_path)


def test_voice_list_is_parsed_once_and_cannot_be_changed_by_callers():
    multi._presets.cache_clear()
    first = multi.voices(multi.VIE)
    first.clear()
    assert multi.voices(multi.VIE)
    assert multi._presets.cache_info().misses == 1


def test_picked_folder_carries_to_new_projects_unless_a_profile_is_saved(tmp_path):
    profile = tmp_path / "default.json"
    space = SimpleNamespace(global_cfg=dict(folder="old", quality=1), mark=lambda: None,
                            active="default", profile_path=lambda name: profile)
    Workspace.remember_folder(space, tmp_path)
    assert Workspace.base(space) == dict(folder=str(tmp_path), quality=1)
    profile.write_text(json.dumps(dict(folder="from profile")))
    assert Workspace.base(space)["folder"] == "from profile"


def test_errors_are_readable_and_logs_hold_locations_only():
    assert "Cài lại" in feedback14.reason(ModuleNotFoundError("x", name="tesserocr"))
    try:
        raise ValueError("secret text")
    except ValueError as exc:
        spots = feedback14.where(exc.__traceback__)
    assert spots.startswith("test_desktop.py:") and "secret" not in spots
