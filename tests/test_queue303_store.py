"""Dependency-free regression for the existing durable mp4 queue mode.

Run: python -m unittest discover -s tests -p test_queue303_store.py
"""
import json
import tempfile
import unittest
from pathlib import Path

from core.queue30 import MODES, Store


class TranscriptQueueTest(unittest.TestCase):
    def test_mp4_route_survives_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = Store(root)
            cfg = {"text": "transcript-digest", "track": None,
                   "settings": {"quick_mp4": True, "quick_original_pct": 30}}
            i = s.add("Phim A", "mp4", root / "project-A", cfg)
            next_id = s.add("Phim B", "voice", root / "project-B", {})
            self.assertEqual(MODES["mp4"], "Transcript → MP3 → MP4")
            self.assertEqual(s.claim(), i)
            self.assertIsNone(s.claim())
            s.change(i, pct=68, marker="voice_pending.json")
            s.con.close()

            s = Store(root)
            s.recover()
            saved = s.get(i)
            self.assertEqual(saved["status"], "paused")
            self.assertEqual(saved["mode"], "mp4")
            self.assertEqual(saved["pct"], 68)
            self.assertEqual(saved["marker"], "voice_pending.json")
            self.assertEqual(json.loads(saved["config"]), cfg)
            s.change(i, status="waiting")
            self.assertEqual(s.claim(), i)
            self.assertEqual(s.get(i)["marker"], "voice_pending.json")
            s.change(i, status="done", marker="", pct=100, output="Phim A_VI.mp4")
            self.assertEqual(s.claim(), next_id)
            s.con.close()


if __name__ == "__main__":
    unittest.main()
