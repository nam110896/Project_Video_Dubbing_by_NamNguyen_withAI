"""Headless tests. No real credentials, network calls or Google charges."""
from unittest import TestCase
from unittest.mock import Mock, patch
from types import SimpleNamespace as NS, MethodType
import sys, ctypes, ctypes.wintypes, ast
from test_queue304 import method, ROOT
from app.english28 import TEXT

def field(value=""):
    w=Mock()
    w.text.return_value=value
    w.clear.side_effect=lambda:setattr(w.text,"return_value","")
    return w

class Release305(TestCase):
    def setUp(self):
        self.gm=NS(translation_credential=Mock(return_value=""),validate_key=method("core/google_modes.py","validate_key"))
    def lab(self):
        lab=NS(m=Mock(background30=False),google_key=field(),cloud_status=Mock(),_cloud_loaded=False,_cloud_error=False,_cloud_session="")
        for fn in ["cloud_value","cloud_message","cloud_refresh","save_cloud","forget_cloud","config"]:
            setattr(lab,fn,MethodType(method("app/lab_tab.py",fn,gm=self.gm),lab))
        return lab
    def test_save_reload_and_forget(self):
        a=self.lab()
        key=field("sample-fake-value")
        self.assertTrue(a.save_cloud(key))
        self.gm.translation_credential.assert_called_once_with("save","sample-fake-value")
        self.assertEqual(key.text(),"")
        self.gm.translation_credential.return_value="sample-fake-value"
        b=self.lab()
        b.cloud_refresh(key)
        self.assertEqual(b.cloud_value(b.google_key),"sample-fake-value")
        key.setPlaceholderText.assert_called_with("*****")
        b.save_cloud(key)
        self.assertEqual(self.gm.translation_credential.call_count,2)
        b.m.ask.return_value=True
        b.forget_cloud(key)
        self.gm.translation_credential.assert_called_with("delete")
        self.assertEqual(b.cloud_value(key),"")
    def test_invalid_and_session_only(self):
        a=self.lab()
        self.assertFalse(a.save_cloud(field("bad value")))
        self.gm.translation_credential.assert_not_called()
        self.gm.translation_credential.side_effect=OSError()
        self.assertTrue(a.save_cloud(field("new-fake-key")))
        self.assertTrue(a._cloud_error)
        self.assertEqual(a.cloud_value(a.google_key),"new-fake-key")
        for k in ["model","extra","language","batch","context","prompt"]:setattr(a,k,Mock())
        a.batch.value.return_value=a.context.value.return_value=1
        self.assertNotIn("new-fake-key",repr(a.config()))
    def test_vault_api(self):
        vault=method("core/google_modes.py","translation_credential",validate_key=self.gm.validate_key)
        api=Mock()
        store={}
        def save(p,flags):
            c=p._obj
            self.assertEqual((c.Type,c.Persist),(1,2))
            store[c.TargetName]=ctypes.string_at(c.CredentialBlob,c.CredentialBlobSize)
            return 1
        def read(t,kind,flags,out):
            if t not in store:return 0
            self.buf=ctypes.create_string_buffer(store[t])
            self.entry=out._obj._type_(CredentialBlob=ctypes.addressof(self.buf),CredentialBlobSize=len(store[t]))
            ctypes.cast(out,ctypes.POINTER(type(out._obj)))[0]=ctypes.pointer(self.entry)
            return 1
        api.CredWriteW.side_effect=save
        api.CredReadW.side_effect=read
        api.CredDeleteW.side_effect=lambda t,*args:bool(store.pop(t,None))
        with patch.object(sys,"platform","win32"),patch.object(ctypes,"WinDLL",return_value=api,create=True),patch.object(ctypes,"get_last_error",return_value=1168,create=True):
            self.assertEqual(vault(),"")
            vault("save","fake-1")
            self.assertEqual(vault(),"fake-1")
            vault("save","fake-2")
            self.assertEqual(vault(),"fake-2")
            self.assertEqual(api.CredFree.call_count,2)
            vault("delete")
            self.assertEqual(vault(),"")
    def test_fifo_guard(self):
        worker=Mock(side_effect=StopIteration)
        node=next(n for n in ast.walk(ast.parse((ROOT/"app/main_window.py").read_text(encoding="utf8"))) if isinstance(n,ast.FunctionDef) and n.name=="run" and len(n.args.args)>1)
        ns=dict(Worker=worker)
        exec(compile(ast.Module([node],type_ignores=[]),"app/main_window.py","exec"),ns)
        run=ns["run"]
        window=Mock(worker=None,pending_voice=None)
        window.dashboard_busy.return_value=True
        run(window,Mock(),Mock())
        worker.assert_not_called()
        window.info.assert_called_once()
        with self.assertRaises(StopIteration):run(window,Mock(),Mock(),preparation=True)
        worker.assert_called_once()
    def test_cleanup_busy(self):
        preview=method("app/cleaning302_ui.py","execute_preview")
        editor=Mock()
        editor.m.dashboard_busy.return_value=True
        with patch.dict(sys.modules,{"app.review33":NS(Details=Mock())}):
            for mode in ("safe","balanced","deep"):
                cfg={"mode":mode}
                preview(editor,cfg,True,"test")
                args=editor.m.run.call_args.kwargs
                self.assertTrue(args["preparation"])
                self.assertEqual(args["args"]["cfg"]["mode"],"safe" if mode=="safe" else "balanced")
                self.assertEqual(cfg["mode"],mode)
            editor.m.ask.assert_called_once()
            editor.m.ask.return_value=False
            preview(editor,{"mode":"deep"},True,"test")
            self.assertEqual(editor.m.run.call_count,3)
    def test_labels(self):
        tr=method("app/appearance28.py","translate",TEXT=TEXT)
        self.assertEqual(tr("Hội thoại (%)"),"Dialogue (%)")
        self.assertEqual(tr("Lưu cài đặt"),"Save settings")
        self.assertEqual(tr("Auto Process • Tạo giọng và xuất MP4 Nhanh"),"Auto Process • Generate speech and export MP4 Fast")
        self.assertEqual(tr("Lưu khóa\nQuên khóa"),"Save key\nForget key")
        self.assertEqual(tr("*****"),"*****")
    def test_switch(self):
        fn=method("app/dashboard30.py","set_language")
        d=Mock()
        b=Mock()
        d.language_pairs=[(b,("Cài đặt","Settings"))]
        for i,caption in [(1,"Settings"),(0,"Cài đặt")]:
            fn(d,i)
            b.setText.assert_called_with(caption)
            self.assertEqual(d.en,i)
