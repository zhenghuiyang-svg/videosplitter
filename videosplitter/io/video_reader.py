"""Read video frames and keyframe positions."""

from __future__ import annotations

import json
import subprocess
from datetime import timedelta
from pathlib import Path
from typing import Iterator

import numpy as np

from videosplitter.utils.ffmpeg import find_ffmpeg, find_ffprobe


def iter_frames_sized(
    path: str, width: int, height: int, *, fps: float | None = None
) -> Iterator[np.ndarray]:
    """Yield decoded frames as BGR numpy arrays. Requires known width/height."""
    frame_size = width * height * 3
    args: list[str] = []
    if fps is not None:
        args.extend(["-vf", f"fps={fps}"])
    args.extend(["-i", path, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"])
    proc = subprocess.Popen(  # noqa: S603
        [str(find_ffmpeg()), "-hide_banner", "-loglevel", "error", *args],
        stdout=subprocess.PIPE,
        bufsize=frame_size * 4,
    )
    assert proc.stdout is not None
    try:
        while True:
            buf = proc.stdout.read(frame_size)
            if len(buf) < frame_size:
                break
            arr = np.frombuffer(buf, dtype=np.uint8).reshape((height, width, 3))
            yield arr
    finally:
        proc.stdout.close()  # type: ignore[union-attr]
        proc.wait()


def read_keyframes(path: str) -> list[timedelta]:
    """Return the timestamps of all keyframes in the video."""
    proc = subprocess.run(  # noqa: S603
        [
            str(find_ffprobe()),
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "frame=pts_time,pict_type",
            "-of", "json",
            path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    out: list[timedelta] = []
    for frame in data.get("frames", []):
        if frame.get("pict_type") == "I":
            pts = frame.get("pts_time")
            if pts is not None:
                out.append(timedelta(seconds=float(pts)))
    return out
