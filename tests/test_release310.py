import sys, unittest, tempfile, os
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch,Mock,MagicMock
from core import transcript310 as tr
from core.queue30 import Store
from core.subtitle_manager import cue

class Release310(unittest.TestCase):
    def test_youtube(self):
        rows,kind,_=tr.parse('Chapter 1: One\n0:000 secondsAngular\n0:088 seconds[Music]\n1:531 minute, 53 secondsWelcome\n15:0015 minutesVăn bản\nSync to video time',950)
        self.assertEqual([(r['text'],r['start']) for r in rows],[('Angular',0),('Welcome',113),('Văn bản',900)])
        self.assertEqual(rows[0]['end'],8)
    def test_multiline(self):
        rows,_,count=tr.parse('WEBVTT\nLanguage: vi\n\n00:00.100 --> 00:05.500\nXin chào\nbạn tôi\n\n00:03.000 --> 00:08.000\nHẹn gặp lại',10)
        self.assertEqual((count,rows[0]['end'],rows[0]['text']),(1,3,'Xin chào bạn tôi'))
    def test_srt(self):
        rows,_,_=tr.parse('1\n00:00:00,000 --> 00:00:03,000\n[Vai B] Hello',5)
        self.assertEqual(rows[0]['speaker'],'B')
    def test_mismatch(self):
        self.assertIn('⚠',tr.issue('Movie EP01.mp4','Movie Ep02_checked.srt',[]))
        self.assertNotIn('⚠',tr.issue('Movie EP01.mp4','Movie EP01_checked.srt',[]))
        with self.assertRaises(ValueError):tr.parse('0:25 Hello',10)
        with self.assertRaises(ValueError):tr.parse('0:12 Hello\n0:04 Test',20)
    def test_history(self):
        with tempfile.TemporaryDirectory() as d:
            m=NS(video=dict(path='A.mp4'),workspace=NS(home=Path(d)),editor=Mock())
            r=[cue(0,1,'Xin chào')]
            tr.record(m,r,'A_checked.srt','SRT','original')
            self.assertEqual(tr.identity(tr.read_txt(tr.directory(m)/'original.txt')),tr.identity(r))
            self.assertIn('A_checked.srt',m.editor.source310.setText.call_args.args[0])
    def test_book(self):
        with patch.dict(sys.modules,{'soundfile':Mock()}):
            from core.reader28 import split
            from core.book27 import expand
            r,_=split('Tôi muốn dùng Google Drive để lưu file của mình.',False)
            self.assertEqual(len(r),1)
            self.assertEqual(r[0]['lang'],'auto')
            self.assertEqual(' '.join(x['text'] for x in expand(r)),r[0]['text'])
            r,_=split(' '.join(['welcome']*34),False)
            self.assertEqual([len(x['text'].split()) for x in r],[15,15,4])
    def test_queue(self):
        with tempfile.TemporaryDirectory() as d:
            store=Store(Path(d))
            for k in ['translate310','dub310']:
                i=store.add('a',k,'b',{'original310':'test'})
                self.assertEqual(store.get(i)['mode'],k)
            store.con.close()
    def test_cloud_target(self):
        client=MagicMock()
        resp=client.Session.return_value.__enter__.return_value.post
        resp.return_value.status_code=200
        resp.return_value.json.return_value={'data':{'translations':[{'translatedText':'Hello'}]}}
        with patch.dict(sys.modules,{'requests':client}):
            from core.translate import translate,GOOGLE
            job=Mock(checkpoint=None,translation_cache310=None)
            r=translate([cue(1,2,'Xin chào')],'Việt',GOOGLE,'test-key',job,'en')
            self.assertEqual(resp.call_args.kwargs['json']['target'],'en')
            self.assertEqual(r[0][1]['text'],'Hello')
            self.assertEqual(r[0][1]['start'],1)
            with self.assertRaises(ValueError):translate([cue(1,2,'Xin chào')],'Việt',GOOGLE,'test-key',job,'vi')
    def test_queue_translation_route(self):
        from test_queue304 import method
        start=Mock()
        run=method("app/runner30.py","start_work",NeedsInput=ValueError)
        rows=[cue(0,1,'Original')]
        for mode in ['translate310','dub310']:
            r=NS(route301=mode,cfg={'original310':tr.identity(rows),'translation310':{'dest':'Anh','idx':5}},editor=NS(rows=lambda:rows),output=Mock(),item={'name':'Film'},studio=Mock())
            r.studio.language.currentIndex.return_value=1
            with patch.dict(sys.modules,{'app.translate_dialog':NS(start=start)}):
                run(r)
                start.assert_called_with(r,r.cfg['translation310'],True,mode=='dub310')
                r.route301=mode
                r.cfg['original310']='changed'
                with self.assertRaisesRegex(ValueError,'Transcript'):run(r)

    def test_translation_cache_and_resume(self):
        from test_queue304 import method
        import json
        client=MagicMock()
        post=client.Session.return_value.__enter__.return_value.post
        post.return_value.status_code=200
        post.return_value.json.return_value={'data':{'translations':[{'translatedText':'Xin chào'}]}}
        with tempfile.TemporaryDirectory() as folder,patch.dict(sys.modules,{'requests':client}):
            from core.translate import translate,GOOGLE,LANG
            import core.google_modes as gm
            start=method("app/translate_dialog.py","start",LANG=LANG,translate=translate,PROVIDERS=[GOOGLE],GOOGLE=GOOGLE,tr=tr,json=json,transcript_txt=tr.transcript_txt,validate=tr.validate,translation_credential=lambda:'fake-key')
            r=[cue(0,1,'Hello')]
            e=NS(rows=lambda:r.copy(),fill=lambda v:r.__setitem__(slice(None),v))
            m=NS(editor=e,workspace=NS(home=Path(folder),flush=lambda x:True),run=lambda fn,done,**kw:done(fn(Mock())),video=dict(path='EP01.mp4',duration=3),cfg={},db=Mock(),generate=Mock(),i=1)
            with patch.object(gm,'requests',client):
                for _ in range(2):
                    start(m,dict(language='Anh',dest='Việt',idx=0,ids=[0],missing=False),True,True)
                    self.assertEqual(r[0]['text'],'Xin chào')
                    self.assertNotIn('fake-key',str(m.cfg))
                self.assertEqual(post.call_count,1)
                self.assertEqual(m.generate.call_count,2)
                self.assertEqual(tr.read_txt(Path(folder)/'Transcript/original.txt')[0]['text'],'Hello')

    def test_piper_missing(self):
        from core.reader28 import require_english
        with tempfile.TemporaryDirectory() as d,patch('config.settings.DATA',Path(d)):
            with self.assertRaisesRegex(ValueError,'Piper English'):require_english()
            p=Path(d)/'English/en_US-lessac-medium.onnx'
            p.parent.mkdir()
            p.write_bytes(b'model')
            with self.assertRaises(ValueError):require_english()
            p.with_suffix('.onnx.json').write_bytes(b'{}')
            require_english()

    def test_original_and_english_output(self):
        from core.export_names import publish_mp4
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.mp4'
            p.write_bytes(b'video')
            job=NS(existing_transcript=True,audio_language='en',check=lambda:None)
            out=publish_mp4(p,[],Path(d),'Sample',job)
            self.assertEqual(out.name,'Sample_EN.mp4')
