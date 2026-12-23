import io, hashlib, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from core import english312 as en


class VoiceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        self.data=[b'model', b'{"audio":{"sample_rate":22050},"espeak":{"voice":"en-us"},"phoneme_id_map":{"a":[1]}}']
        self.progress=[]
        self.probe=self.enterContext(patch.object(en,'probe'))
        self.enterContext(patch.object(en,'SHA256',hashlib.sha256(self.data[0]).hexdigest()))
        def fetch(url,timeout):
            stream=io.BytesIO(self.data[en.FILES.index(url.removeprefix(en.BASE))])
            stream.geturl=lambda:url
            return stream
        self.fetch=self.enterContext(patch.object(en,'urlopen',side_effect=fetch))
        for name in en.FILES:(self.folder/name).write_bytes(b'old')

    def run_install(self,source=None,cancel=lambda:False):
        en.install(self.folder,self.progress.append,cancel,source)

    def check_files(self,expected):
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()),list(en.FILES))
        self.assertEqual([(self.folder/n).read_bytes() for n in en.FILES],expected)

    def test_both_files(self):
        self.run_install()
        self.check_files(self.data)
        self.probe.assert_called_once()
        self.assertEqual(self.progress[-1],98)

    def test_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name,data in zip(en.FILES,self.data):(Path(tmp)/name).write_bytes(data)
            self.run_install(tmp)
        self.fetch.assert_not_called()
        self.check_files(self.data)

    def test_bad_model(self):
        self.data[0]=b'html'
        with self.assertRaisesRegex(ValueError,'SHA-256'):self.run_install()
        self.check_files([b'old']*2)

    def test_bad_json(self):
        self.data[1]=b'broken'
        with self.assertRaises(ValueError):self.run_install()
        self.check_files([b'old']*2)

    def test_network_error(self):
        self.fetch.side_effect=TimeoutError()
        with self.assertRaises(TimeoutError):self.run_install()
        self.check_files([b'old']*2)

    def test_cancel(self):
        with self.assertRaises(en.Cancelled):self.run_install(cancel=lambda:bool(self.progress))
        self.check_files([b'old']*2)

    def test_speech_failure(self):
        self.probe.side_effect=RuntimeError()
        with self.assertRaises(RuntimeError):self.run_install()
        self.check_files([b'old']*2)

    def test_rollback(self):
        replace=Path.replace
        def fail(p,to):
            if p.name==en.MODEL and to.parent==self.folder:raise PermissionError()
            return replace(p,to)
        with patch.object(Path,'replace',fail),self.assertRaises(PermissionError):self.run_install()
        self.check_files([b'old']*2)
