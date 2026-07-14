"""Locate bundled ffmpeg/ffprobe binaries and run them safely."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any

from videosplitter.models import VideoInfo


# ---------------------------------------------------------------------------
# Binary discovery
# ---------------------------------------------------------------------------


def _project_root() -> Path:
    """Resolve the project root. Works in dev (editable install) and PyInstaller."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    # Dev: this file is videosplitter/utils/ffmpeg.py -> project root is two levels up
    return Path(__file__).resolve().parents[2]


def _candidate_paths(binary_name: str) -> list[Path]:
    """Return candidate locations for an ffmpeg-family binary, in priority order."""
    root = _project_root()
    is_windows = os.name == "nt"
    exe_suffix = ".exe" if is_windows else ""
    name = binary_name + exe_suffix
    return [
        root / "thirdparty" / name,
        root / "thirdparty" / binary_name,
        root / "ffmpeg" / "bin" / name,
        root / "_internal" / "thirdparty" / name,
        root / "bin" / name,
    ]


def _is_executable(path: Path) -> bool:
    """Check if a path is an executable file. On Windows, just check is_file()."""
    if not path.is_file():
        return False
    if os.name == "nt":
        return True  # Windows uses file extension, not execute bit
    return os.access(path, os.X_OK)


def find_ffmpeg() -> Path:
    """Locate the ffmpeg binary. Raises FileNotFoundError if none can be found."""
    for candidate in _candidate_paths("ffmpeg"):
        if _is_executable(candidate):
            return candidate
    found = shutil.which("ffmpeg")
    if found:
        return Path(found)
    raise FileNotFoundError(
        "ffmpeg binary not found. Place it in thirdparty/ or install ffmpeg on PATH."
    )


def find_ffprobe() -> Path:
    """Locate the ffprobe binary. Raises FileNotFoundError if none can be found."""
    for candidate in _candidate_paths("ffprobe"):
        if _is_executable(candidate):
            return candidate
    found = shutil.which("ffprobe")
    if found:
        return Path(found)
    raise FileNotFoundError(
        "ffprobe binary not found. Place it in thirdparty/ or install ffprobe on PATH."
    )


# ---------------------------------------------------------------------------
# Running the binaries
# ---------------------------------------------------------------------------


def run_ffmpeg(
    args: list[str],
    *,
    ffmpeg: Path | None = None,
    stdin: bytes | None = None,
    capture: bool = True,
    check: bool = True,
) -> subprocess.CompletedProcess:
    """Run ffmpeg with the given args. Returns the CompletedProcess."""
    exe = str(ffmpeg or find_ffmpeg())
    cmd = [exe, "-hide_banner", "-y", *args]
    return subprocess.run(  # noqa: S603
        cmd,
        input=stdin,
        capture_output=capture,
        text=True,
        check=check,
    )


def run_ffprobe(
    args: list[str],
    *,
    ffprobe: Path | None = None,
) -> subprocess.CompletedProcess:
    """Run ffprobe with the given args. Returns the CompletedProcess."""
    exe = str(ffprobe or find_ffprobe())
    cmd = [exe, "-hide_banner", *args]
    return subprocess.run(cmd, capture_output=True, text=True, check=True)  # noqa: S603


# ---------------------------------------------------------------------------
# Probing metadata
# ---------------------------------------------------------------------------


def get_video_info(path: str, *, ffprobe: Path | None = None) -> VideoInfo:
    """Return a VideoInfo for the given file path."""
    proc = run_ffprobe(
        ["-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
        ffprobe=ffprobe,
    )
    data: dict[str, Any] = json.loads(proc.stdout)
    return _parse_probe(data, path)


def _parse_probe(data: dict[str, Any], path: str) -> VideoInfo:
    video_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    audio_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    if not video_streams:
        raise ValueError(f"no video stream in {path}")
    v = video_streams[0]

    fps = _parse_fps(v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1")
    width = int(v.get("width", 0))
    height = int(v.get("height", 0))
    codec = v.get("codec_name", "unknown")
    bitrate = int(v.get("bit_rate") or data.get("format", {}).get("bit_rate") or 0)
    duration_s = float(data.get("format", {}).get("duration", 0.0))
    container = (data.get("format", {}).get("format_name") or "").split(",")[0] or "unknown"

    return VideoInfo(
        path=path,
        duration=timedelta(seconds=duration_s),
        width=width,
        height=height,
        fps=fps,
        codec=codec,
        container=container,
        bitrate=bitrate,
        has_audio=bool(audio_streams),
    )


def _parse_fps(rate: str) -> float:
    """Parse a ffprobe rate string like '30/1' into 30.0."""
    if "/" in rate:
        num, den = rate.split("/", 1)
        try:
            n = float(num)
            d = float(den)
            if d == 0:
                return 0.0
            return n / d
        except ValueError:
            return 0.0
    try:
        return float(rate)
    except ValueError:
        return 0.0
