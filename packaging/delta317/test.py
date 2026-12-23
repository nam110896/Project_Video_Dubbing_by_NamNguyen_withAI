from pathlib import Path
import tempfile,sys,subprocess,os
from zipfile import ZipFile
src=Path(__file__).resolve().parent
root=src.parents[1]
z=ZipFile(sys.argv[1])
exe=Path(sys.argv[2]).resolve()
# The simulated loader does not validate OS and subsystem versions.
import struct
image=exe.read_bytes()
pe=struct.unpack_from("<I",image,60)[0]
assert image[pe:pe+4]==b"PE\0\0"
assert struct.unpack_from("<H",image,pe+4)[0]==0x8664
assert struct.unpack_from("<HH",image,pe+24+48)==(6,0), "Unexpected PE subsystem version"
files={}
for folder in ('app','tts','core'):
 for p in (root/folder).glob('*.py'):
  name=p.relative_to(root).as_posix()
  old=z.read(name) if name in z.namelist() else None
  if old!=p.read_bytes():files[name]=(old,p.read_bytes())
with tempfile.TemporaryDirectory() as t:
 runner=Path(t)/'test'
 subprocess.run(['gcc','-O2',str(src/'test_pe.c'),'-o',runner],check=True)
 for case in ('normal','partial','wrong','custom','BUSY','CANCEL','FAIL','REG'):
  w=Path(t)/case
  app=w/'Programs/VietnameseSubtitleAIDubberPro'
  internal=app/'_internal'
  before={}
  for i,(n,(old,new)) in enumerate(files.items()):
   p=internal/n
   p.parent.mkdir(parents=True,exist_ok=True)
   data=old
   if case=='custom' and i==0:data=b'custom'
   if case=='partial' and i==0:data=new
   if data:p.write_bytes(data)
   before[n]=data
  (app/'VietnameseSubtitleAIDubberPro.exe').touch()
  version=w/'version'
  version.write_text('3.0.4' if case=='wrong' else '3.1.6')
  prev=version.read_text()
  success=case in ('normal','partial')
  for _ in range(2 if success else 1):
   rc=subprocess.run([runner,exe],cwd=w,env={**os.environ,case:'1'}).returncode
   assert rc==(0 if success or case=='CANCEL' else 1),(case,rc)
   assert version.read_text()==('3.1.7' if success else prev)
   for n,(old,new) in files.items():
    p=internal/n
    assert (p.read_bytes() if p.exists() else None)==(new if success else before[n]),(case,n)
    if success and before[n]==old and old:assert next(app.glob('backup*/_internal/'+n)).read_bytes()==old
  print(case,'OK')
