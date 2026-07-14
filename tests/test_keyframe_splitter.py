"""Tests for KeyframeSplitter."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from videosplitter.config import KeyframeSplitConfig
from videosplitter.engines.keyframe_splitter import KeyframeSplitter
from videosplitter.models import SplitMode, VideoInfo


def test_keyframe_splitter_uses_keyframes() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    cfg = KeyframeSplitConfig(min_gap=1.0)
    splitter = KeyframeSplitter(cfg, info)
    kfs = [timedelta(0), timedelta(seconds=2), timedelta(seconds=5), timedelta(seconds=7)]
    meta = splitter.build_segments_from_keyframes(kfs)
    assert meta.mode == SplitMode.KEYFRAME
    assert len(meta.segments) == 4
    assert meta.segments[0].start == timedelta(0)
    assert meta.segments[0].end == timedelta(seconds=2)
    assert meta.segments[-1].end == timedelta(seconds=10)


@pytest.mark.integration
def test_keyframe_splitter_real_video(synthetic_video: Path) -> None:
    info = VideoInfo(
        path=str(synthetic_video), duration=timedelta(seconds=6), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    cfg = KeyframeSplitConfig(min_gap=0.5)
    splitter = KeyframeSplitter(cfg, info)
    meta = splitter.split(str(synthetic_video))
    assert meta.mode == SplitMode.KEYFRAME
    assert len(meta.segments) >= 1
