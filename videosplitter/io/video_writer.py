"""Write video segments and thumbnails using ffmpeg."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

from videosplitter.config import OutputConfig
from videosplitter.models import Segment
from videosplitter.utils.ffmpeg import find_ffmpeg, run_ffmpeg
from videosplitter.utils.timecode import seconds_to_timecode


def _keyframe_safe_bounds(src: str, seg: Segment) -> tuple[timedelta, timedelta]:
    """Expand the segment bounds to the nearest preceding/following keyframe."""
    from videosplitter.io.video_reader import read_keyframes
    kfs = read_keyframes(src)
    if not kfs:
        return seg.start, seg.end
    start = seg.start
    end = seg.end
    for k in kfs:
        if k <= seg.start:
            start = k
        if k >= seg.end and end == seg.end:
            end = k
            break
    if end <= start:
        end = seg.end
    return start, end


def split_segment(
    src: str,
    seg: Segment,
    out_path: str,
    *,
    output_config: OutputConfig,
    keyframe_safe: bool = False,
) -> None:
    """Write a single segment from ``src`` to ``out_path`` using stream copy when possible."""
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    if output_config.overwrite and Path(out_path).exists():
        Path(out_path).unlink()
    start, end = _keyframe_safe_bounds(src, seg) if keyframe_safe else (seg.start, seg.end)
    ss = seconds_to_timecode(start.total_seconds(), always_ms=True)
    to = seconds_to_timecode((end - start).total_seconds(), always_ms=True)
    args: list[str] = ["-ss", ss, "-i", src, "-t", to]
    if output_config.copy_codec:
        args.extend(["-c", "copy"])
    else:
        args.extend(["-c:v", "libx264", "-c:a", "aac"])
    args.extend(["-avoid_negative_ts", "make_zero", "-movflags", "+faststart"])
    args.extend(["-loglevel", output_config.ffmpeg_loglevel, out_path])
    run_ffmpeg(args, check=True)


def split_segment_keyframe(
    src: str,
    seg: Segment,
    out_path: str,
    *,
    output_config: OutputConfig,
) -> None:
    """Same as split_segment but always snaps to keyframes (no re-encode possible)."""
    split_segment(src, seg, out_path, output_config=output_config, keyframe_safe=True)


def write_thumbnail(
    src: str,
    at: timedelta,
    out_path: str,
    *,
    output_config: OutputConfig | None = None,
) -> None:
    """Extract a single frame from ``src`` at timestamp ``at`` to ``out_path``."""
    output_config = output_config or OutputConfig()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    if Path(out_path).exists():
        Path(out_path).unlink()
    ss = seconds_to_timecode(at.total_seconds(), always_ms=False)
    args = [
        "-ss", ss,
        "-i", src,
        "-frames:v", "1",
        "-vf", f"scale={output_config.thumbnail_width}:-1",
        "-q:v", "2",
        "-loglevel", output_config.ffmpeg_loglevel,
        out_path,
    ]
    run_ffmpeg(args, check=True)
