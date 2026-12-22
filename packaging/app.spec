from pathlib import Path
root = Path(SPECPATH).parent
data = [(str(root/p),p) for p in ('assets','bin','notices','models')]
from PyInstaller.utils.hooks import collect_all,copy_metadata
data.extend([(str(root/"app"/name),"app") for name in ("Skill_VietCheck_v6.md","Mau_lenh_VietCheck_v6.txt")])
data.append((str(root/'vieneu'/'assets'),'vieneu/assets'))
data.append((str(root/'core'/'cleaning_rules302.json'),'core'))
dlls=[]
imports=[]
for pkg in ['sea_g2p','edge_tts','piper','tesserocr','onnxruntime','azure.cognitiveservices.speech','google.cloud.texttospeech','_soundfile_data']:
    d,b,h=collect_all(pkg)
    data.extend(d)
    dlls.extend(b)
    imports.extend(h)
for dist in ['google-cloud-texttospeech','piper-tts','google-api-core','google-auth','grpcio']:
    data.extend(copy_metadata(dist))
a = Analysis([str(root/'main.py')], pathex=[str(root)], binaries=dlls, datas=data,
             hiddenimports=imports+['PySide6.QtMultimedia','PySide6.QtMultimediaWidgets'],
             hookspath=[], runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz,a.scripts,[],exclude_binaries=True,name='VietnameseSubtitleAIDubberPro',
          console=False,debug=False,strip=False,upx=False,icon=str(root/'assets/app.ico'))
coll = COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name='VietnameseSubtitleAIDubberPro')
