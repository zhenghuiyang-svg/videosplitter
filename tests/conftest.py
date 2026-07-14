"""Shared pytest fixtures. Builds a synthetic 5-second test video on demand."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest


def _has_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None


@pytest.fixture(scope="session")
def ffmpeg_binary() -> str:
    if not _has_ffmpeg():
        pytest.skip("ffmpeg not on PATH; integration tests skipped")
    return shutil.which("ffmpeg")  # type: ignore[return-value]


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
