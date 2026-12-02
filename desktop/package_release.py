"""Package the files needed by the Windows installer and in-app updater."""
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from updater import ASSET, LAUNCHER, ROOT_FILES, allowed, installed_version, unpack

output = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / ASSET
files = [ROOT / name for name in ROOT_FILES if (ROOT / name).is_file()]
for directory in ("engine", "dist"):
    files.extend(p for p in (ROOT / directory).iterdir() if p.is_file() and allowed(p.relative_to(ROOT).as_posix()))
with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as bundle:
    for path in sorted(files):
        bundle.write(path, path.relative_to(ROOT).as_posix())

if not (ROOT / LAUNCHER).is_file():
    raise SystemExit("Build the Windows launcher before packaging.")
from tempfile import TemporaryDirectory
with TemporaryDirectory() as directory:
    unpack(output, Path(directory), installed_version(ROOT))
print(output)
