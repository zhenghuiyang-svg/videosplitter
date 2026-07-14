# PyInstaller spec for VideoSplitter.
# Build: pyinstaller packaging/app.spec
# Output: dist/videosplitter/  (--onedir, NOT --onefile)

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None
project_root = Path(SPECPATH).parent  # type: ignore[name-defined]  # noqa: F821

# Heavy native deps we need to gather binaries for
HEAVY_DEPS = [
    "cv2",
    "numpy",
    "faster_whisper",
    "easyocr",
    "face_recognition",
    "scenedetect",
    "textual",
]

hiddenimports = []
for dep in HEAVY_DEPS:
    hiddenimports.extend(collect_submodules(dep))

datas = []
# CSS
datas.append((str(project_root / "videosplitter" / "ui" / "styles.tcss"), "videosplitter/ui"))
# TCSS for textual (textual scans for these at runtime)
try:
    datas += collect_data_files("textual")
except Exception:
    pass
# OpenCV's Haar cascade XML
try:
    import cv2 as _cv2
    cv2_data = Path(_cv2.__file__).parent / "data"
    if cv2_data.exists():
        for xml in cv2_data.glob("*.xml"):
            datas.append((str(xml), "cv2/data"))
except Exception:
    pass

binaries = []
# Bundle our ffmpeg / ffprobe from thirdparty/
for fname in ("ffmpeg", "ffmpeg.exe", "ffprobe", "ffprobe.exe"):
    candidate = project_root / "thirdparty" / fname
    if candidate.exists():
        binaries.append((str(candidate), "thirdparty"))

# Bundle EasyOCR model files (user-data, not source)
try:
    import easyocr
    easyocr_root = Path(easyocr.__file__).parent
    for sub in ("craft", "craft_utils", "dbnet_utils", "recognition", "utils"):
        p = easyocr_root / sub
        if p.exists():
            datas.append((str(p), f"easyocr/{sub}"))
except Exception:
    pass

a = Analysis(
    [str(project_root / "videosplitter" / "app.py")],
    pathex=[str(project_root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[str(project_root / "packaging" / "rthooks")],
    hooksconfig={},
    runtime_hooks=[
        str(project_root / "packaging" / "rthooks" / "pyi_rth_ffmpeg.py"),
        str(project_root / "packaging" / "rthooks" / "pyi_rth_models.py"),
    ],
    excludes=[
        "torch",
        "torchvision",
        "torchaudio",
        "matplotlib",
        "pytest",
        "tests",
    ],
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="videosplitter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="videosplitter",
)

# Copy thirdparty ffmpeg/ffprobe next to the executable for runtime
import shutil
import os

coll_target = Path("dist") / "videosplitter"
coll_target.mkdir(parents=True, exist_ok=True)
for fname in ("ffmpeg", "ffmpeg.exe", "ffprobe", "ffprobe.exe", "LICENSE-FFMPEG"):
    src = project_root / "thirdparty" / fname
    if src.exists():
        shutil.copy2(src, coll_target / fname)