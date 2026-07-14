"""Shared pytest fixtures. Builds a synthetic 5-second test video on demand."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest


def _find_ffmpeg() -> str | None:
    """Find ffmpeg: first on PATH, then in project thirdparty/."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    # Check bundled thirdparty/
    project_root = Path(__file__).resolve().parent.parent
    for name in ("ffmpeg.exe", "ffmpeg"):
        candidate = project_root / "thirdparty" / name
        if candidate.is_file():
            return str(candidate)
    return None


@pytest.fixture(scope="session")
def ffmpeg_binary() -> str:
    path = _find_ffmpeg()
    if not path:
        pytest.skip("ffmpeg not found on PATH or in thirdparty/; integration tests skipped")
    return path


@pytest.fixture()
def synthetic_video(tmp_path: Path, ffmpeg_binary: str) -> Path:
    """Build a 6-second 320x240 25fps test pattern with two hard cuts."""
    out = tmp_path / "synthetic.mp4"
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    for i, color in enumerate(["red", "green", "blue"]):
        sub = src_dir / f"p{i}.mp4"
        subprocess.run(
            [  # noqa: S603
                ffmpeg_binary,
                "-y",
                "-f", "lavfi",
                "-i", f"color=c={color}:s=320x240:d=2:r=25",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                str(sub),
            ],
            check=True,
            capture_output=True,
        )
    list_file = src_dir / "list.txt"
    list_file.write_text("\n".join(f"file '{p.name}'" for p in sorted(src_dir.glob("p*.mp4"))))
    subprocess.run(
        [  # noqa: S603
            ffmpeg_binary,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(list_file),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            str(out),
        ],
        check=True,
        capture_output=True,
    )
    return out
