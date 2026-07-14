"""Tests for scene detectors."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.detectors.scene import get_scene_detector
from videosplitter.models import TransitionType, VideoInfo


def test_scene_cut_dataclass() -> None:
    cut = SceneCut(time=timedelta(seconds=1), kind=TransitionType.HARD_CUT, confidence=0.9)
    assert cut.time == timedelta(seconds=1)
    assert cut.kind == TransitionType.HARD_CUT
    assert cut.confidence == 0.9


def test_base_detector_is_abstract() -> None:
    with pytest.raises(TypeError):
        BaseDetector()  # type: ignore[abstract]


def test_get_scene_detector_returns_instances() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    for name in ("content", "threshold", "wipe_slide", "dissolve"):
        det = get_scene_detector(name, SceneSplitConfig(detector=name), info)
        assert isinstance(det, BaseDetector)


def test_get_scene_detector_unknown_raises() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    with pytest.raises(ValueError):
        get_scene_detector("bogus", SceneSplitConfig(), info)


@pytest.mark.integration
def test_hard_cut_finds_cuts(synthetic_video: Path) -> None:
    info = VideoInfo(
        path=str(synthetic_video), duration=timedelta(seconds=6), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    det = get_scene_detector("content", SceneSplitConfig(threshold=10.0, min_scene_length=0.5), info)
    cuts = det.detect(str(synthetic_video))
    assert len(cuts) >= 1
    assert all(isinstance(c, SceneCut) for c in cuts)