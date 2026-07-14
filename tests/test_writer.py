"""Tests for I/O layer."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path

import pytest

from videosplitter.io.video_reader import read_keyframes
from videosplitter.io.video_writer import split_segment, write_thumbnail
from videosplitter.io.metadata_writer import write_split_metadata
from videosplitter.models import (
    ErrorMode,
    Segment,
    SplitMetadata,
    SplitMode,
    VideoInfo,
)
from videosplitter.config import OutputConfig


@pytest.mark.integration
def test_read_keyframes_returns_timedeltas(synthetic_video: Path) -> None:
    kfs = read_keyframes(str(synthetic_video))
    assert len(kfs) >= 2
    assert all(isinstance(k, timedelta) for k in kfs)
    assert kfs[0] < timedelta(seconds=1)


@pytest.mark.integration
def test_split_segment_writes_file(synthetic_video: Path, tmp_path: Path) -> None:
    seg = Segment(
        index=0,
        start=timedelta(0),
        end=timedelta(seconds=1),
        reason="test",
    )
    out = tmp_path / "clip.mp4"
    split_segment(str(synthetic_video), seg, str(out), output_config=OutputConfig(overwrite=True))
    assert out.exists()
    assert out.stat().st_size > 0


@pytest.mark.integration
def test_write_thumbnail_writes_image(synthetic_video: Path, tmp_path: Path) -> None:
    out = tmp_path / "thumb.jpg"
    write_thumbnail(str(synthetic_video), timedelta(seconds=1), str(out))
    assert out.exists()
    assert out.stat().st_size > 100


def test_metadata_writer_writes_valid_json(tmp_path: Path) -> None:
    meta = SplitMetadata(
        source=VideoInfo(
            path="x.mp4",
            duration=timedelta(seconds=4),
            width=320,
            height=240,
            fps=25.0,
            codec="h264",
            container="mp4",
            bitrate=500_000,
            has_audio=False,
        ),
        mode=SplitMode.TIME,
        error_mode=ErrorMode.TOLERANT,
        segments=[
            Segment(index=0, start=timedelta(0), end=timedelta(seconds=2), reason="t"),
            Segment(index=1, start=timedelta(seconds=2), end=timedelta(seconds=4), reason="t"),
        ],
    )
    out = write_split_metadata(meta, str(tmp_path), "x")
    assert out.exists()
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["mode"] == "time"
    assert len(data["segments"]) == 2
