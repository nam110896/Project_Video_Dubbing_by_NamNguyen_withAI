"""Offline regression contracts. No Qt, private media, secrets or paid endpoints."""
import ast
from copy import deepcopy
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core import cleaning302 as engine
from core import proof, user_filters
from core.queue30 import Store, MODES
from core.subtitle_manager import read_srt, srt, validate
from core.subtitle_processor import cue

ROOT = Path(__file__).resolve().parents[1]


def doc(name):
    return (ROOT / "docs" / (name + ".md")).read_text(encoding="utf8")


class Contracts(unittest.TestCase):
    def setUp(self):
        self.work = TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.base = Path(self.work.name)
        sandbox = patch.object(user_filters, "DIRECTORY", self.base / "filters")
        sandbox.start()
        self.addCleanup(sandbox.stop)

    def config(self, mode="balanced"):
        return engine.snapshot314(mode, root=self.base / "dictionary")

    def test_traceability(self):
        expected = {f"{i:03d}" for i in range(1, 35)}
        for name in ("FEATURE_INVENTORY", "PROJECT_REQUIREMENTS", "TEST_MATRIX"):
            text = doc(name)
            for prefix in ("FEAT", "REQ"):
                ids = re.findall(r"\b"+prefix+r"-(\d{3})\b", text)
                self.assertTrue(expected <= set(ids), (name, expected-set(ids)))
        for row in doc("FEATURE_INVENTORY").splitlines():
            if row.startswith("| FEAT-"):
                for file in row.split("|")[6].split():
                    self.assertTrue((ROOT / file).is_file(), file)

    def test_editor_and_auto_entry_points(self):
        for file, calls in {
            "app/cleaning302_ui.py": {"engine.snapshot314", "engine.analyze"},
            "app/subtitle_ocr_tab.py": {"cleaning302.policy", "cleaning302.analyze"},
            "app/main_window.py": {"cleaning302.policy", "cleaning302.analyze"},
        }.items():
            tree = ast.parse((ROOT / file).read_text(encoding="utf8"))
            found = {ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
            self.assertTrue(calls <= found, (file, calls-found))

    def test_release_inputs(self):
        source = (ROOT/"core/properties17.py").read_text(encoding="utf8")
        version = re.search(r'^VERSION = "([0-9.]+)"', source, re.M)[1]
        for kind in ("Full", "Update"):
            nsi = (ROOT/"packaging"/f"{kind}_{version}.nsi").read_text(encoding="utf8")
            self.assertIn(f"{version}.exe", nsi)
        self.assertIn("restore314.py", (ROOT/"packaging"/f"Update_{version}.nsi").read_text())

    def test_old_snapshot_and_new_round_trip(self):
        source = [dict(cue(i, i+1, "Mừng con đã về."), id=20+i) for i in (1,2)]
        original = deepcopy(source)
        old = engine.snapshot(root=self.base)
        self.assertEqual(engine.result(engine.analyze(source,old)), original)
        decisions = engine.analyze(source,self.config())
        self.assertEqual([r for d in decisions for r in d['group']], original)
        out = engine.result(decisions)
        validate(out, 4)
        dest = self.base / "check.srt"
        srt(dest, out)
        saved = read_srt(dest)
        self.assertEqual([(x['id'],x['start'],x['end']) for x in saved],[(21,1,3)])
        self.assertEqual(source,original)

    def test_parallel_queue_client_cannot_remove_running_job(self):
        self.assertTrue({"mp4","book","review","dub310","translate310","auto","full301","mux301"} <= MODES.keys())
        db = Store(self.base)
        other = Store(self.base)
        self.addCleanup(db.con.close)
        self.addCleanup(other.con.close)
        cfg = self.config()
        i = db.add("One","mp4","one",dict(cleaning302=cfg))
        self.assertEqual(db.claim(), i)
        j = other.add("Two","book","two",{})
        self.assertIsNone(other.claim())
        other.remove(i)
        self.assertEqual(json.loads(db.get(i)["config"])["cleaning302"],cfg)
        db.change(i,status="paused",pct=51,marker="point")
        self.assertEqual(other.claim(),j)
        self.assertEqual(other.get(i)["marker"],"point")

    def test_no_rank_fallback(self):
        with patch.object(proof, "MODELS", self.base):
            result = engine.result(engine.analyze([cue(0,1,"I love3 you"),cue(1,2,"I love you")], self.config()))
            self.assertEqual([(r["text"],r["start"]) for r in result],[("I love you",0)])

    def test_controls_and_names(self):
        rows = [cue(i,i+1,t) for i,t in enumerate(("Còn 12 phút nữa.","Còn 13 phút nữa.","Mắt tích","Ừ","AI","13%"))]
        cfg = self.config()
        cfg["protect"].append("Mắt tích")
        self.assertEqual(engine.result(engine.analyze(rows,cfg)), rows)
        self.assertEqual(engine.result(engine.analyze(rows,self.config("safe"))), rows)

    def test_r01_preserve_verb(self):
        row = cue(0,1,"Con gói quà tặng mẹ.")
        self.assertEqual(engine.result(engine.analyze([row],self.config())),[row])

    def test_r01_preserve_subject(self):
        row = cue(0,1,"Bà nãy giờ đi đâu vậy?")
        self.assertEqual(engine.result(engine.analyze([row],self.config())),[row])

    def test_r02_dense_noise_has_specific_review_flag(self):
        row = cue(0,1,"R4 #7Xz 53 A3 zz4+ F77 0023 9 8 A33 X2 § Z72 0")
        decision = engine.analyze([row],self.config())[0]
        self.assertTrue(any(flag.startswith("OCR-DENSE") for flag in decision['flags']))

    def test_r01_confirmed_context_and_ai_guard(self):
        cfg = self.config()
        row = cue(0,1,"Có một người con gói rất đẹp.")
        fixed = engine.result(engine.analyze([row],cfg))
        self.assertEqual(fixed[0]["text"], "Có một người con gái rất đẹp.")
        row = cue(0,1,"Con gói quà.")
        self.assertEqual(engine.guard_ai([row],[([row],dict(row,text="Con gái quà."))],cfg),[([row],row)])

    def test_r02_protect_repeats_and_legacy(self):
        text = "R4 #7Xz 53 A3 zz4+ F77 0023 9 8 A33 X2 § Z72 0"
        rows = [cue(i,i+1,text) for i in (1,2)]
        cfg = self.config()
        decisions = engine.analyze(rows,cfg)
        self.assertEqual(engine.result(decisions),rows)
        self.assertTrue(all(d.get("review315") and not d["apply"] for d in decisions))
        self.assertFalse(engine.analyze(rows,cfg,noise=False)[0].get("review315"))
        cfg.pop("review315")
        self.assertFalse(engine.analyze(rows,cfg)[0].get("review315"))

    def test_r02_controls(self):
        from core.context315 import dense
        for text in ("Ngày 23/12/2026, giảm 30% còn 120.000 đồng.", "A10 B20 C30 D40 E50 F60",
                     "Giá 2 áo 3 quần là 200.000 đồng, bớt 5%.", "1 2 3 4 5 6 7 8 9 10"):
            self.assertFalse(dense(text),text)

    def test_review_filter_and_undo(self):
        from types import SimpleNamespace as Obj
        from unittest.mock import Mock
        from test_queue304 import method
        rows = [cue(i,i+1,t) for i,t in enumerate(("Con gói quà.", "Xin chào."))]
        hidden = {}
        dialog = Obj(indices=[0,1],work=[([r],r,True,False) for r in rows],
                     table=Obj(setRowHidden=hidden.__setitem__),flagged314=set(),
                     review315={id(rows[0])},filter302=Obj(currentIndex=lambda:5))
        method("app/review33.py","filter_rows")(dialog)
        self.assertEqual(hidden,{0:False,1:True})
        expand = method("app/review33.py","expand")
        self.assertEqual(expand((rows,None,True,False)),rows)
        editor = Obj(snapshot=rows,history=[],m=Obj(ask=lambda _:True),fill=Mock())
        method("app/subtitle_editor_tab.py","undo_review")(editor)
        editor.fill.assert_called_once_with(rows)
