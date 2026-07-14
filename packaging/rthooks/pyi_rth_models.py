"""PyInstaller runtime hook: pre-seed ML model cache locations.

When frozen, the user's HOME points to wherever the OS thinks it is. Some
PyInstaller sandboxes write to a temp dir; we override common cache env
vars so EasyOCR / faster-whisper / TransNetV2 / Silero find a writable
location next to the executable.
"""

import os
from pathlib import Path


def _exe_parent() -> Path:
    import sys
    return Path(sys.executable).resolve().parent


def _redirect(name: str) -> None:
    target = _exe_parent() / "models" / name
    target.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault(f"{name.upper()}_HOME", str(target))
    os.environ.setdefault(f"XDG_{name.upper()}_HOME", str(target))


_redirect("hf")  # HuggingFace cache (faster-whisper pulls from here)
os.environ.setdefault("EASYOCR_MODULE_PATH", str(_exe_parent() / "models" / "easyocr"))
os.environ.setdefault("TORCH_HOME", str(_exe_parent() / "models" / "torch"))