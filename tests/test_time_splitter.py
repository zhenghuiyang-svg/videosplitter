"""Tests for TimeSplitter."""

from __future__ import annotations

from datetime import timedelta

from videosplitter.config import TimeSplitConfig
from videosplitter.engines.time_splitter import TimeSplitter
from videosplitter.models import SplitMode, VideoInfo


def test_time_splitter_basic() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    cfg = TimeSplitConfig(segment_duration=3.0)
    splitter = TimeSplitter(cfg, info)
    meta = splitter.build_segments()
    assert meta.mode == SplitMode.TIME
    assert len(meta.segments) == 4
    assert meta.segments[0].start == timedelta(0)
    assert meta.segments[0].end == timedelta(seconds=3)
    assert meta.segments[3].end == timedelta(seconds=10)


def test_time_splitter_partial_last_segment() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    cfg = TimeSplitConfig(segment_duration=7.0, min_segment_duration=2.0)
    splitter = TimeSplitter(cfg, info)
    meta = splitter.build_segments()
    assert len(meta.segments) == 2
    assert meta.segments[1].end == timedelta(seconds=10)


def test_time_splitter_drops_short_tail() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    cfg = TimeSplitConfig(segment_duration=8.0, min_segment_duration=3.0)
    splitter = TimeSplitter(cfg, info)
    meta = splitter.build_segments()
    assert len(meta.segments) == 1
