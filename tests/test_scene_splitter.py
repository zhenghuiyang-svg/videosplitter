"""Tests for SceneSplitter."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import SceneCut
from videosplitter.engines.scene_splitter import SceneSplitter
from videosplitter.models import SplitMode, TransitionType, VideoInfo


def test_scene_splitter_with_mocked_cuts() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    cfg = SceneSplitConfig(min_scene_length=1.0)
    splitter = SceneSplitter(cfg, info)
    cuts = [
        SceneCut(time=timedelta(seconds=3), kind=TransitionType.HARD_CUT, confidence=0.9),
        SceneCut(time=timedelta(seconds=7), kind=TransitionType.FADE, confidence=0.7),
    ]
    meta = splitter.build_segments_from_cuts(cuts)
    assert meta.mode == SplitMode.SCENE
    assert len(meta.segments) == 3
    # segment 0 is the leading head (no transition), then HARD_CUT, then FADE
    assert meta.segments[0].start == timedelta(0)
    assert meta.segments[1].transition == TransitionType.HARD_CUT
    assert meta.segments[2].transition == TransitionType.FADE


@pytest.mark.integration
def test_scene_splitter_real_video(synthetic_video: Path) -> None:
    info = VideoInfo(
        path=str(synthetic_video), duration=timedelta(seconds=6), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    cfg = SceneSplitConfig(detector="content", threshold=10.0, min_scene_length=0.5)
    splitter = SceneSplitter(cfg, info)
    meta = splitter.split(str(synthetic_video))
    assert meta.mode == SplitMode.SCENE
    assert len(meta.segments) >= 2
