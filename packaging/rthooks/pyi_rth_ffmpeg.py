"""PyInstaller runtime hook: ensure the bundled ffmpeg is discoverable."""

import os
import shutil
import sys
from pathlib import Path


def _bundle_dir() -> Path:
    return Path(getattr(sys, "_MEIPASS", "."))


def _maybe_copy_from_internal() -> None:
    bundle = _bundle_dir()
    exe_dir = Path(sys.executable).parent
    candidates_internal = [
        bundle / "thirdparty" / "ffmpeg",
        bundle / "thirdparty" / "ffmpeg.exe",
        bundle / "thirdparty" / "ffprobe",
        bundle / "thirdparty" / "ffprobe.exe",
    ]
    for src in candidates_internal:
        if not src.exists():
            continue
        dst = exe_dir / src.name
        if not dst.exists():
            try:
                shutil.copy2(src, dst)
                if os.name != "nt":
                    dst.chmod(0o755)
            except OSError:
                pass


def _extend_path() -> None:
    bundle = _bundle_dir()
    thirdparty = bundle / "thirdparty"
    if thirdparty.exists():
        sep = ";" if os.name == "nt" else ":"
        os.environ["PATH"] = str(thirdparty) + sep + os.environ.get("PATH", "")


_maybe_copy_from_internal()
_extend_path()