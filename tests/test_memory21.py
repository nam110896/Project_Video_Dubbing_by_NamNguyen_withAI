import ctypes as c
import threading
from concurrent.futures import ThreadPoolExecutor
import unittest
from unittest.mock import patch
from core import properties17 as m
from core import performance18 as perf


class WindowsMemoryTests(unittest.TestCase):
    def test_layout(self):
        self.assertEqual(c.sizeof(m.Memory), 64)
        self.assertEqual(c.sizeof(m.Counters), 8 + 8*c.sizeof(c.c_size_t))
        self.assertEqual(m.Counters.working.offset, 8+c.sizeof(c.c_size_t))

    def test_parallel_reads(self):
        gate=threading.Barrier(8, timeout=10)
        @c.CFUNCTYPE(c.c_int, c.POINTER(m.Memory))
        def system(p):
            p.contents.total=16*perf.G
            p.contents.available=6*perf.G
            return p.contents.length==64
        @c.CFUNCTYPE(c.c_int,c.c_void_p,c.POINTER(m.Counters),c.c_uint32)
        def process(h,p,n):
            p.contents.working=h
            return n==p.contents.cb==c.sizeof(m.Counters)
        def handle():
            gate.wait()
            return threading.get_ident()
        def worker(_):
            for _ in range(100):
                self.assertEqual(m._windows_ram(),(16*perf.G,6*perf.G,threading.get_ident()))
        with patch.object(m,"_system_reader",return_value=system), patch.object(m,"_process_reader",return_value=(handle,process)):
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(worker,range(8)))

    def test_process_error_preserves_machine_ram(self):
        def system(ptr):
            ptr._obj.total=8*perf.G
            ptr._obj.available=2*perf.G
            return True
        with patch.object(m,"_system_reader",return_value=system), patch.object(m,"_process_reader",side_effect=c.ArgumentError("LP_Counters")):
            self.assertEqual(m._windows_ram(), (8*perf.G,2*perf.G,None))

    def test_system_error_preserves_app_ram(self):
        def process(h,p,n):
            p._obj.working=512
            return True
        with patch.object(m,"_system_reader",side_effect=OSError()), patch.object(m,"_process_reader",return_value=(lambda:1,process)):
            self.assertEqual(m._windows_ram(), (None,None,512))

    def test_missing_api(self):
        with patch.object(m,"_system_reader",side_effect=OSError()), patch.object(m,"_process_reader",side_effect=AttributeError()), patch.object(m,"ram_process",m._windows_ram):
            self.assertEqual(perf.current()["workers"],1)
            self.assertIsNone(m.Monitor().sample({},False)["app_ram_bytes"])

    @unittest.skipUnless(m.os.name=="nt","Windows only")
    def test_real_windows(self):
        with ThreadPoolExecutor(8) as pool:
            for total,free,rss in pool.map(lambda _:m.ram_process(),range(200)):
                self.assertTrue(total>=free>=0 and rss>0)
