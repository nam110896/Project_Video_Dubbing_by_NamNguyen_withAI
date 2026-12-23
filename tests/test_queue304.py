"""Headless routing and audio tests, with Qt and optional MDX replaced by stubs."""
import ast
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch
from config.settings import digest
from core.export_names import publish_mp4
from core.subtitle_manager import validate

ROOT = Path(__file__).resolve().parents[1]

def method(file, name, **deps):
    tree = ast.parse((ROOT / file).read_text(encoding="utf8"))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    ns = dict(Path=Path, digest=digest, __package__=file.split("/")[0], **deps)
    exec(compile(ast.Module([fn], type_ignores=[]), file, "exec"), ns)
    return ns[name]

class Queue304(unittest.TestCase):
    def test_optional_mdx(self):
        resolve = method("core/audio_mixer.py", "resolve_mix")
        check = Mock(side_effect=FileNotFoundError())
        job = NS(report=Mock())
        with patch.dict(sys.modules, {"core.separate":NS(MODEL="model",check_mdx=check)}):
            for mode in (2,4):
                o = dict(mode=mode,voice=.95,original=.27,dialog=.64,music=.8)
                self.assertEqual(resolve(o,job),dict(o,mode=3))
                self.assertEqual(o["mode"],mode)
            check.side_effect = ValueError("bad model")
            self.assertEqual(resolve(o,job)["mode"],3)
            check.side_effect = None
            self.assertIs(resolve(o,job),o)
            check.reset_mock()
            for mode in (0,1,3):
                o=dict(mode=mode)
                self.assertIs(resolve(o,job),o)
            check.assert_not_called()

    def test_route(self):
        proc=NS(records=Mock(),resume=Mock(),VOICE={"mp4"})
        work=method("app/runner30.py","start_work",process15=proc,NeedsInput=ValueError)
        rows=[dict(text="Xin chào",start=0,end=2,speaker="A",confidence=0,status="ocr")]
        r=NS(cfg={"text":digest(rows),"track":"stale.mp3"},route301="mp4",mode="mp4",
             editor=NS(rows=Mock(return_value=rows)),item={"name":"Tập 1","marker":""},
             status=Mock(),output=Mock(),generate=Mock())
        work(r)
        r.generate.assert_called_once_with(False,direct_mp4=True)
        r.output.refresh_tracks.assert_not_called()
        r.item["marker"]="voice_pending.json"
        proc.records.return_value=[(Path(r.item["marker"]),dict(mode="ocr",rows=rows))]
        with self.assertRaisesRegex(ValueError,"Checkpoint"):work(r)
        proc.records.return_value=[(Path(r.item["marker"]),dict(mode="mp4",rows=rows))]
        work(r)
        proc.resume.assert_called_once()
        r.editor.rows.return_value=[]
        with self.assertRaisesRegex(ValueError,"TXT/SRT"):work(r)
        r.editor.rows.return_value=[dict(rows[0],text="Khác")]
        with self.assertRaisesRegex(ValueError,"đã đổi"):work(r)

    def test_export_no_new_transcript(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules,{"core.local229":NS(remember=Mock())}):
            root=Path(tmp)
            src=root/"input_transcript.txt"
            src.write_bytes(b"original")
            vid=root/"temp.mp4"
            vid.write_bytes(b"test")
            out=publish_mp4(vid,[],root,"Phim",NS(check=Mock(),existing_transcript=True))
            self.assertEqual(out.read_bytes(),b"test")
            self.assertEqual(list(root.rglob("*.txt")),[src])
            self.assertEqual(src.read_bytes(),b"original")

    def test_existing_rows(self):
        rows=[dict(text="Xin chào",start=0,end=2,speaker="A",confidence=0,status="ocr")]
        quote=method("app/main_window.py","quote",validate=validate,plan=lambda *a:([],dict(usd=0,chars=0,cached=0,requests=0)))
        r=NS(route301="mp4",require=lambda:{"duration":3},editor=NS(rows=lambda:rows),studio=NS(ready310=Mock(),cfg=lambda:{"backend":"Piper"},cost=Mock()),workspace=NS(voice_dir=lambda:None))
        self.assertEqual(quote(r)[0],rows)
        rows[0]["end"]=-1
        with self.assertRaises(ValueError):quote(r)

    def test_queue_preflight(self):
        import os
        from core.queue30 import Store, signature
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            vid=root/"ep.mp4"
            vid.write_bytes(b"source")
            txt=root/"ep.srt"
            txt.write_text("1\n00:00:00,100 --> 00:00:01,100\nXin chào.\n\n",encoding="utf8")
            dialog=Mock()
            tts=dict(backend="Piper",voices={"A":"Test"})
            rows=[]
            db=Store(root)
            r=NS(page30=0,book_index=12,mode=NS(currentData=lambda:"mp4"),worker=None,
                 video={"path":str(vid),"duration":3},editor=NS(rows=lambda:rows),
                 d=NS(tr3=lambda vi,en:vi,db=db,refresh=Mock()),tabs=Mock(),status=Mock(),
                 workspace=NS(home=root,portable=None,snapshot=lambda:{"tts":tts}),
                 studio=NS(cfg=lambda:tts,ready310=Mock(),backend=NS(currentText=lambda:tts["backend"])),output=NS(path=NS(text=lambda:tmp),name=NS(text=lambda:"Ep")),
                 show_rows=rows.extend,save30=Mock(),edit=None,close=lambda:True)
            def load():
                from core.transcript310 import parse
                name=dialog.getOpenFileName()[0]
                if not name:return False
                rows.extend(parse(Path(name).read_text(encoding="utf8"),3,name)[0])
                return True
            r.editor.load=load
            submit=method("app/dashboard30.py","submit",TRANSLATION={"translate310","dub310"},shutil=__import__("shutil"),os=os,QFileDialog=dialog,signature=signature,
                          QInputDialog=NS(getItem=lambda *a:("",False)))
            with patch.dict(sys.modules,{"core.video_exporter":NS(check_name=lambda *a:True)}):
                dialog.getOpenFileName.return_value=("", "")
                submit(r,False)
                self.assertFalse(db.all())
                dialog.getOpenFileName.return_value=(str(txt), "")
                submit(r,False)
                self.assertEqual(db.all()[0]["mode"],"mp4")
                self.assertEqual(rows[0]["text"],"Xin chào.")
                dialog.reset_mock()
                submit(r,False)
                dialog.getOpenFileName.assert_not_called()
                self.assertEqual(len(db.all()),2)
                tts["backend"]="Azure"
                submit(r,False)
                self.assertEqual(len(db.all()),2)
            db.con.close()

    def test_basic_fallback_real_ffmpeg(self):
        import subprocess, shutil
        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpeg")
        resolve=method("core/audio_mixer.py","resolve_mix")
        mix=method("core/audio_mixer.py","mix",resolve_mix=resolve)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules,{
            "core.performance18":NS(boundary=lambda:None),
            "core.separate":NS(MODEL="missing",check_mdx=Mock(side_effect=FileNotFoundError()))}):
            root=Path(tmp)
            for name,hz in (("speech",440),("original",660)):
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"sine=frequency={hz}:duration=1",root/(name+".wav")],check=True)
            opt=dict(mode=4,voice=1,original=.3,dialog=.6,music=.8,track=root/"speech.wav",normalize=False,fade=0)
            video=dict(duration=1,audio="aac",path=root/"original.wav")
            inputs,graph,index=mix(video,[],[],opt,root,None,NS(report=Mock()),mp4=True)
            self.assertIn("volume=0.3",graph)
            self.assertEqual(opt["mode"],4)
            subprocess.run(["ffmpeg","-v","error",*map(str,inputs),"-filter_complex",graph,"-map","[finished]","-c:a","aac",root/"mix.m4a"],check=True)
            self.assertGreater((root/"mix.m4a").stat().st_size,1000)
