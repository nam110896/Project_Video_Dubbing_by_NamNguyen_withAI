"""Build a Windows x64 3.1.7 delta on Linux using the GCC Microsoft ABI."""
import subprocess as sp,sys,re,os,struct as s,tempfile,json
from pathlib import Path
from zipfile import ZipFile
src=Path(__file__).resolve().parent
root=src.parents[1]
base=ZipFile(sys.argv[1])
out=Path(sys.argv[2]).resolve()
os.chdir(tempfile.mkdtemp())
def run(*cmd):return sp.check_output(cmd,text=True)
def align(x,a=4096):return (x+a-1)//a*a
files={}
for folder in ['app','core','tts']:
 for p in sorted((root/folder).glob('*.py')):
  name=p.relative_to(root).as_posix()
  old=base.read(name) if name in base.namelist() else b''
  new=p.read_bytes()
  if old!=new:files[name]=(old,new)
assert 'core/properties17.py' in files and b'3.1.6' in files['core/properties17.py'][0]
files['core/properties17.py']=files.pop('core/properties17.py')
asm=['.section .rodata,"a"']
decl=[];cases=[]
for i,(name,(old,new)) in enumerate(files.items()):
 for sym,b in [('o',old),('n',new)]:
  sym+=str(i)
  Path(sym).write_bytes(b or b'0')
  asm+=['.global '+sym,sym+':','.incbin "'+sym+'"']
  decl.append('extern const char '+sym+'[];')
 path=json.dumps('_internal\\'+name.replace('/','\\'))
 cases.append('case %d:return (File){L%s,o%d,n%d,%d,%d};'%(i,path,i,i,len(old),len(new)))
Path('files.h').write_text('\n'.join(decl)+f'\n#define COUNT {len(files)}\nstatic File file_at(int i){{switch(i){{'+''.join(cases)+'default:__builtin_unreachable();}}')
Path('payload.s').write_text('\n'.join(asm)+'\n')
run('as','payload.s','-o','payload.o')
run('gcc','-O2','-I.','-mabi=ms','-mno-red-zone','-fshort-wchar','-fno-stack-protector','-ffreestanding','-fno-builtin','-fpie','-fno-tree-slp-vectorize','-fno-jump-tables','-fno-tree-switch-conversion','-fno-asynchronous-unwind-tables','-Wall','-Werror','-c',str(src/'update.c'),'-o','main.o')
dlls={'kernel32.dll':[],'user32.dll':[],'advapi32.dll':[]}
for name in re.findall(r'^API\((\w+),',(src/'update.c').read_text(),re.M):
 dlls['advapi32.dll' if name.startswith('Reg') else 'user32.dll' if name=='MessageBoxW' else 'kernel32.dll'].append(name)
b=bytearray(80)
def reserve(size):offset=len(b);b.extend(bytes(size));return offset
def string(x):offset=len(b);b.extend(x+b'\0');return offset
ilt=[reserve(8*(1+len(names))) for names in dlls.values()]
iat=[reserve(8*(1+len(names))) for names in dlls.values()]
iend=len(b)
imports=['.section .idata,"aw"','table:','.incbin "imports.bin"']
for k,names in enumerate(dlls.values()):
 for j,name in enumerate(names):imports+=['.global '+name,f'.set {name},table+{iat[k]+8*j}']
Path('imports.s').write_text('\n'.join(imports)+'\n.section .data,"aw"\n.quad start\n')
baseaddr=0x140000000
Path('layout').write_text('''ENTRY(start)
SECTIONS { . = 0x140001000;
.text : { *(.text*) }
. = ALIGN(4096);
.rdata : { *(.rodata*) }
. = ALIGN(4096);
.data : { *(.data*) }
. = ALIGN(4096);
.bss (NOLOAD) : { *(.bss*) }
. = ALIGN(4096);
.idata : { *(.idata) }
/DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) }
}''')
def link():
 Path('imports.bin').write_bytes(b)
 run('as','imports.s','-o','imports.o')
 run('ld','-T','layout','-z','noexecstack','--emit-relocs','-o','image','main.o','payload.o','imports.o')
 return {f[2]:int(f[0],16)-baseaddr for l in run('nm','image').splitlines() if len(f:=l.split())==3}
rva=link()['table']
for k,(dll,names) in enumerate(dlls.items()):
 s.pack_into('<5I',b,k*20,rva+ilt[k],0,0,rva+string(dll.encode()),rva+iat[k])
 for j,name in enumerate(names):
  if len(b)%2:b.append(0)
  val=rva+string(b'\0\0'+name.encode())
  for off in (ilt[k],iat[k]):s.pack_into('<Q',b,off+8*j,val)
symbols=link()
assert symbols['table']==rva
types=re.findall(r'R_X86_64_\w+',run('readelf','-rW','image'))
assert types.count('R_X86_64_64')==1 and set(types)<={'R_X86_64_PC32','R_X86_64_PLT32','R_X86_64_64'},set(types)
flags={'.text':0x60000020,'.rdata':0x40000040,'.data':0xc0000040,'.bss':0xc0000080,'.idata':0xc0000040}
sections=[]
for line in run('objdump','-h','image').splitlines():
 x=line.split()
 if len(x)<5 or x[1] not in flags:continue
 name=x[1];size=int(x[2],16);pos=int(x[3],16)-baseaddr
 data=b''
 if name!='.bss':
  run('objcopy','-O','binary','-j',name,'image','raw')
  data=Path('raw').read_bytes()
  assert len(data)==size
 if name=='.data':
  assert len(data)==8 and s.unpack('<Q',data)[0]==symbols['start']+baseaddr
  anchor=pos
 sections.append((name,pos,size,data,flags[name]))
rs=align(rva+len(b))
manifest=b'<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0"><assemblyIdentity name="VietDubPro.Update317" version="3.1.7.0" processorArchitecture="amd64" type="win32"/><trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges><requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo></assembly>'
res=bytearray(88)
for off,id in [(0,24),(24,1),(48,1033)]:s.pack_into('<HHII',res,off+12,0,1,id,(0x80000000|off+24) if off!=48 else 72)
s.pack_into('<4I',res,72,rs+88,len(manifest),65001,0)
res.extend(manifest)
sections.extend([('.rsrc',rs,len(res),res,0x40000040),('.reloc',rs+4096,12,s.pack('<IIHH',anchor,12,0xa000,0),0x42000040)])
raw=bytearray();headers=b'';prev=4096
for name,pos,size,data,flag in sections:
 assert pos==prev,(name,pos,prev)
 prev=align(pos+size)
 headers+=s.pack('<8s6I2HI',name.encode(),size,pos,align(len(data),512),1024+len(raw) if data else 0,0,0,0,0,flag)
 raw.extend(data.ljust(align(len(data),512),b'\0'))
code=align(sections[0][2],512)
# PE subsystem compatibility is independent of the application patch number.
subsystem_version=(6,0)
opt=s.pack('<HBBIIIIIQIIHHHHHHIIIIHHQQQQII',0x20b,1,0,code,len(raw)-code,sections[3][2],symbols['start'],4096,baseaddr,4096,512,6,0,3,1,*subsystem_version,0,prev,1024,0,2,0x8160,1048576,65536,1048576,65536,0,16)
dirs=[(0,0)]*16
dirs[1]=(rva,80);dirs[2]=(rs,len(res));dirs[5]=(rs+4096,12);dirs[12]=(rva+iat[0],iend-iat[0])
hdr=b'MZ'.ljust(60,b'\0')+s.pack('<I',128)+bytes(64)+b'PE\0\0'+s.pack('<HHIIIHH',0x8664,len(sections),0,0,0,240,0x22)+opt+b''.join(s.pack('<II',*x) for x in dirs)+headers
assert len(hdr)<=1024
out.write_bytes(hdr.ljust(1024,b'\0')+raw)
print(Path.cwd(),len(files),len(raw),out)
