from pathlib import Path
import shutil, zipfile, struct, sys
import lief, pefile
from PyInstaller.archive.writers import CArchiveWriter, ZlibArchiveWriter
from PyInstaller.archive.readers import CArchiveReader

base = Path("VietnameseSubtitleAIDubberPro")
out = base / "dist/VietnameseSubtitleAIDubberPro"
dest = out / "_internal"
dest.mkdir(parents=True, exist_ok=True)
py = Path("py")
for folder in ["app", "assets", "bin", "notices", "config", "tts", "core", "models"]:
    if (base / folder).exists():
        shutil.copytree(
            base / folder,
            dest / folder,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
for f in [*py.glob("*.dll"), *py.glob("*.pyd"), py / "LICENSE.txt"]:
    shutil.copy(f, dest)
with (
    zipfile.ZipFile(py / "python312.zip") as z,
    zipfile.ZipFile(dest / "base_library.zip", "w") as lib,
):
    for name in z.namelist():
        lib.writestr(name, z.read(name))
for source in (Path("win"), Path("cloud")):
    ignored = shutil.ignore_patterns(
        "__pycache__", "*.pyc", "*.whl", "tests", "test", "*.lib", "*.pdb"
    )
    for item in source.iterdir():
        if item.name in [
            "bin",
            "__pycache__",
            "sympy",
            "mpmath",
            "share",
            "isympy.py",
        ] or item.name.endswith((".whl", ".pth")):
            continue
        if source.name == "win" and item.name.startswith(("google", "protobuf")):
            continue
        if item.is_dir():
            shutil.copytree(item, dest / item.name, dirs_exist_ok=True, ignore=ignored)
        else:
            shutil.copy(item, dest)
qt = py / "PySide6"
for lib in ["msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "concrt140.dll"]:
    shutil.copy(qt / lib, dest)
deps = {f.name.lower(): f for f in qt.glob("*.dll")}
files = [
    *qt.glob("*.py"),
    *qt.glob("av*.dll"),
    *qt.glob("sw*.dll"),
    *qt.glob("plugins/multimedia/*.dll"),
    qt / "plugins/platforms/qwindows.dll",
    qt / "plugins/imageformats/qico.dll",
    qt / "plugins/imageformats/qjpeg.dll",
    *py.glob("shiboken6/*.py"),
    *py.glob("shiboken6/*.dll"),
    py / "shiboken6/Shiboken.pyd",
]
files += [
    qt / ("Qt" + m + ".pyd")
    for m in ["Core", "Gui", "Widgets", "Network", "Multimedia", "MultimediaWidgets"]
]
while files:
    f = files.pop()
    target = dest / f.relative_to(py)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(f, target)
    if f.suffix == ".py":
        continue
    pe = pefile.PE(str(f), fast_load=True)
    pe.parse_data_directories(directories=[1, 13])
    for entry in getattr(pe, "DIRECTORY_ENTRY_IMPORT", []) + getattr(
        pe, "DIRECTORY_ENTRY_DELAY_IMPORT", []
    ):
        key = entry.dll.decode().lower()
        if key in deps:
            files.append(deps.pop(key))
    pe.close()
print([p.name for p in (dest / "PySide6").glob("*.dll")])
boot = py / "PyInstaller/bootloader/Windows-64bit-intel/runw.exe"
binary = lief.PE.parse(str(boot))
root = lief.PE.ResourceDirectory()


def directory(parent, i):
    node = lief.PE.ResourceDirectory()
    node.id = i
    return parent.add_child(node)


def add(parent, i, data):
    child = directory(parent, i)
    obj = lief.PE.ResourceData(list(data))
    obj.id = 0
    child.add_child(obj)


ico = (base / "assets/app.ico").read_bytes()
icons = directory(root, 3)
group = ico[:6]
for i in range(struct.unpack_from("<H", ico, 4)[0]):
    offset = 6 + 16 * i
    size, pos = struct.unpack_from("<II", ico, offset + 8)
    add(icons, i + 1, ico[pos : pos + size])
    group += ico[offset : offset + 12] + struct.pack("<H", i + 1)
add(directory(root, 14), 1, group)
from PyInstaller.utils.win32.winmanifest import create_application_manifest

add(directory(root, 24), 1, create_application_manifest())
binary.set_resources(root)
binary.write("launcher.exe")
Path("bootstrap.py").write_text("""import sys,os
sys.frozen=True
sys.prefix=sys.exec_prefix=sys._MEIPASS
sys.dont_write_bytecode=True
qt=os.path.join(sys._MEIPASS,'PySide6')
os.environ['QT_PLUGIN_PATH']=os.path.join(qt,'plugins')
os.environ['QT_QPA_PLATFORM_PLUGIN_PATH']=os.path.join(qt,'plugins','platforms')
if sys.platform=='win32':
    handles=[os.add_dll_directory(os.path.join(sys._MEIPASS,p)) for p in ('PySide6','shiboken6','onnxruntime/capi','piper','numpy.libs','cv2','azure/cognitiveservices/speech')]
""")
ZlibArchiveWriter("empty.pyz", [])
entries = [
    ("pyi-contents-directory _internal", "", False, "o"),
    ("PYZ.pyz", "empty.pyz", False, "z"),
    ("bootstrap", "bootstrap.py", True, "s"),
    ("main", str(base / "main.py"), True, "s"),
]
CArchiveWriter("app.pkg", entries, "python312.dll")
exe = out / "VietnameseSubtitleAIDubberPro.exe"
exe.write_bytes(Path("launcher.exe").read_bytes() + Path("app.pkg").read_bytes())
print(CArchiveReader(str(exe)).toc)
print(lief.PE.parse(str(exe)).resources_manager.print(2))
