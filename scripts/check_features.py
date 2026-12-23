"""Run the headless feature gate in a temporary app profile."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SUITES = ("test_queue303_store", "test_queue304", "test_release305",
          "test_release310", "test_release311", "test_release312",
          "test_release313", "test_feature_contracts")


def main():
    with tempfile.TemporaryDirectory() as folder:
        env = dict(os.environ, LOCALAPPDATA=folder, PYTHONPATH=str(ROOT / "tests"),
                   PYTHONUTF8="1", QT_QPA_PLATFORM="offscreen")
        for command in (
            ["compileall", "-q", "app", "core", "config", "tts", "tests", "packaging", "scripts"],
            ["unittest", "-v", *SUITES],
            ["pytest", "--noconftest", "-q", "tests/test_cleaning302.py",
             "tests/test_restore314.py", "tests/test_frames316.py", "tests/test_similarity317.py", "tests/test_cleaning3110.py", "tests/test_dependencies.py", "tests/test_import318.py", "tests/test_preservation.py", "tests/test_fit_cache.py", "tests/test_pipeline.py", "tests/test_queue_flow.py", "tests/test_desktop.py", "tests/test_baseline_ui.py", "tests/test_narration_guard.py", "tests/test_qa_subtitles.py", "tests/test_qa_tts.py", "tests/test_qa_media.py", "tests/test_qa_recovery.py", "tests/test_update_manifest.py",
             "tests/test_book27.py::test_split", "tests/test_book27.py::test_portable", "-k", "not test_gui"],
            # Editor window; needs conftest.py for the generated sample video.
            ["pytest", "-q", "tests/test_editor317.py", "tests/test_import_ui318.py", "tests/test_replace3110.py"],
        ):
            subprocess.run([sys.executable, "-m", *command], cwd=ROOT, env=env, check=True)


if __name__ == "__main__":
    main()
