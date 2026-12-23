"""Build the checked-in 3.0.5 updater or export a clean tracked source archive."""
import argparse
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED
from assemble_full import tool

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--makensis", help="Path to NSIS compiler")
    p.add_argument("--source-zip", action="store_true", help="Also ZIP tracked source files from a Git clone")
    args = p.parse_args()
    (ROOT / "dist").mkdir(exist_ok=True)
    subprocess.run([args.makensis or tool("makensis"), str(ROOT / "packaging/Update_3.0.5.nsi")], cwd=ROOT, check=True)
    if args.source_zip:
        paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0")
        target = ROOT / "dist/VideoDubberPro_Source_Code_3.0.5.zip"
        with ZipFile(target, "w", ZIP_DEFLATED) as z:
            for name in sorted(set(paths)):
                path = ROOT / name
                if not name or not path.is_file() or name.startswith("dist/"):
                    continue
                if name.startswith("releases/") and path.suffix.lower() not in (".txt", ".md", ".json"):
                    continue
                z.write(path, name)
        print(target)


if __name__ == "__main__":
    main()
