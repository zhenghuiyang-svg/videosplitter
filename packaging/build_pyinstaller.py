"""Build the PyInstaller --onedir distribution.

Run from the project root:
    python packaging/build_pyinstaller.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPEC = PROJECT_ROOT / "packaging" / "app.spec"
DIST = PROJECT_ROOT / "dist"


def main() -> int:
    if not SPEC.exists():
        print(f"spec not found: {SPEC}", file=sys.stderr)
        return 1
    if DIST.exists():
        shutil.rmtree(DIST)
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", str(SPEC)]
    print("running:", " ".join(cmd))
    rc = subprocess.call(cmd, cwd=PROJECT_ROOT)
    if rc != 0:
        return rc
    target = DIST / "videosplitter"
    print(f"build complete: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())