"""Build the python-build-standalone-based distribution.

The end-user distribution contains:
  dist/
    videosplitter/                 (Windows: videosplitter.bat, Linux: videosplitter.sh)
      python/                      (extracted CPython from python-build-standalone)
      site-packages/               (pip-installed dependencies)
      thirdparty/                  (ffmpeg, ffprobe, LICENSE-FFMPEG)
      README.txt

The launcher script sets PYTHONHOME and PYTHONPATH to the bundled runtime
and site-packages, then execs ``python -m videosplitter``.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DIST = PROJECT_ROOT / "dist"
PYTHON_VERSION = "3.12.7"

_PBS_RELEASES = (
    "https://github.com/astral-sh/python-build-standalone/releases/download"
)


def _pbs_url() -> str:
    machine = platform.machine().lower()
    if machine in ("x86_64", "amd64"):
        arch = "x86_64"
    elif machine in ("aarch64", "arm64"):
        arch = "aarch64"
    else:
        raise RuntimeError(f"unsupported arch: {machine}")
    if os.name == "nt":
        suffix = "pc-windows-msvc-shared-install_only.tar.gz"
    elif sys.platform == "darwin":
        suffix = "apple-darwin-install_only.tar.gz"
    else:
        suffix = "unknown-linux-gnu-install_only.tar.gz"
    tag = f"{PYTHON_VERSION}"
    base = f"cpython-{PYTHON_VERSION}+{tag}"
    return f"{_PBS_RELEASES}/{tag}/{base}-{arch}-{suffix}"


def _download(url: str, dest: Path) -> None:
    print(f"downloading {url}")
    with urllib.request.urlopen(url) as r, dest.open("wb") as out:  # noqa: S310
        shutil.copyfileobj(r, out)


def _extract_tarball(archive: Path, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "r:gz") as tf:
        tf.extractall(target)


def _install_deps(python_exe: Path, requirements: Path) -> None:
    cmd = [
        str(python_exe),
        "-m",
        "pip",
        "install",
        "--no-warn-script-location",
        "-r",
        str(requirements),
    ]
    subprocess.check_call(cmd)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep-archive", action="store_true")
    args = parser.parse_args()

    target = DIST / "videosplitter"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)

    # 1. Download and extract CPython
    archive = PROJECT_ROOT / "build" / "python.tar.gz"
    archive.parent.mkdir(parents=True, exist_ok=True)
    if not archive.exists():
        _download(_pbs_url(), archive)

    python_dir = target / "python"
    _extract_tarball(archive, python_dir)
    if not args.keep_archive:
        archive.unlink()

    # Pick the right binary
    if os.name == "nt":
        python_exe = python_dir / "python.exe"
    else:
        python_exe = python_dir / "bin" / "python3"

    # 2. Install project + deps into a site-packages dir
    site_packages = target / "site-packages"
    site_packages.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(site_packages)
    subprocess.check_call(
        [str(python_exe), "-m", "pip", "install", "--no-warn-script-location", "--target", str(site_packages), "-r", str(PROJECT_ROOT / "requirements.txt")],
        env=env,
    )
    subprocess.check_call(
        [str(python_exe), "-m", "pip", "install", "--no-warn-script-location", "--target", str(site_packages), str(PROJECT_ROOT)],
        env=env,
    )

    # 3. Copy ffmpeg/ffprobe into thirdparty/
    thirdparty = target / "thirdparty"
    thirdparty.mkdir(parents=True, exist_ok=True)
    for fname in ("ffmpeg", "ffmpeg.exe", "ffprobe", "ffprobe.exe", "LICENSE-FFMPEG"):
        src = PROJECT_ROOT / "thirdparty" / fname
        if src.exists():
            shutil.copy2(src, thirdparty / fname)

    # 4. Write launcher scripts
    if os.name == "nt":
        launcher = target / "videosplitter.bat"
        launcher.write_text(
            "@echo off\r\n"
            "set PYTHONHOME=%~dp0python\r\n"
            "set PYTHONPATH=%~dp0site-packages\r\n"
            "\"%~dp0python\\python.exe\" -m videosplitter %*\r\n"
        )
    else:
        launcher = target / "videosplitter.sh"
        launcher.write_text(
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            'DIR="$(cd "$(dirname "$0")" && pwd)"\n'
            'export PYTHONHOME="$DIR/python"\n'
            'export PYTHONPATH="$DIR/site-packages"\n'
            'exec "$DIR/python/bin/python3" -m videosplitter "$@"\n'
        )
        launcher.chmod(0o755)

    readme = target / "README.txt"
    readme.write_text(
        "VideoSplitter\n"
        "=============\n\n"
        "Run:\n"
        "  Windows:  videosplitter.bat\n"
        "  Linux:    ./videosplitter.sh\n\n"
        "No Python or ffmpeg installation required.\n"
    )

    print(f"embedded build complete: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())