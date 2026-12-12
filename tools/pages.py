"""Stage only the public player and the exact cartridge shipped by this repo."""

from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
target = root / "build/pages"
if target.exists():
    shutil.rmtree(target)
shutil.copytree(root / "web", target)
shutil.copyfile(root / "dist/cairnlight.sfc", target / "cairnlight.sfc")
print("Staged the static player in build/pages")
