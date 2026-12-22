"""Create 3.0.2 cumulative updater script and source package from prior release."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re
root=Path(__file__).resolve().parents[1]
previous=root/"packaging/Update_3.0.1.nsi"
s=previous.read_text().replace("3.0.1","3.0.2").replace('StrCmp $0 "3.0.2" supported','StrCmp $0 "3.0.1" supported\n  StrCmp $0 "3.0.2" supported').replace("đến 3.0.0","đến 3.0.1").replace("Dashboard • Video, sách và hàng đợi FIFO.","Thanh lọc V2 • Từ điển lỗi OCR và học từ transcript.")
for n in ("app/cleaning302_ui.py","core/cleaning302.py","core/cleaning_rules302.json"):
    file=n.replace("/","\\");folder=n.split("/")[0]
    block=rf'''  SetOutPath "$INSTDIR\_internal\{folder}"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\{file}" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.0.2\{file}" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\{file}" "$INSTDIR\backup_before_3.0.2\{folder}"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.0.2\{file}" 0 failed
  File "..\{file}"
  IfErrors failed
'''
    s=s.replace('  WriteRegStr HKCU',block+'  WriteRegStr HKCU',1)
(root/"packaging/Update_3.0.2.nsi").write_text(s)
(root/"packaging/Full_3.0.2.nsi").write_text((root/"packaging/Full_3.0.1.nsi").read_text().replace("3.0.1","3.0.2"))
# Source set includes previous release, new data, tests and installer scripts.
with ZipFile(root.parent/"VideoDubberPro_Source_Code_2.2.35.zip") as z:
    files={n for n in z.namelist() if not n.endswith("/")}
files|={"core/queue30.py","app/dashboard30.py","app/runner30.py","tests/test_queue30.py",
        "tests/test_modes301.py","README_3.0.0.md","README_3.0.1.md","README_3.0.2.md",
        "app/cleaning302_ui.py","core/cleaning302.py","core/cleaning_rules302.json","tests/test_cleaning302.py","packaging/build_update_302.py"}
files|={f"packaging/{kind}_{v}.nsi" for kind in ("Full","Update") for v in ("3.0.0","3.0.1","3.0.2")}
out=root.parent/"deliver302";out.mkdir(exist_ok=True)
with ZipFile(out/"VideoDubberPro_Source_Code_3.0.2.zip","w",ZIP_DEFLATED) as z:
    for n in sorted(files):z.write(root/n,n)
