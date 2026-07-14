"""Tests for configuration classes."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from videosplitter.config import (
    EventSplitConfig,
    KeyframeSplitConfig,
    OutputConfig,
    SceneSplitConfig,
    TimeSplitConfig,
)


def test_time_split_defaults() -> None:
    cfg = TimeSplitConfig()
    assert cfg.segment_duration == 60.0
    assert cfg.min_segment_duration == 1.0
    assert cfg.preserve_keyframes is True


def test_time_split_invalid_duration() -> None:
    with pytest.raises(ValidationError):
        TimeSplitConfig(segment_duration=0.0)


def test_scene_split_defaults() -> None:
    cfg = SceneSplitConfig()
    assert cfg.detector == "content"
    assert cfg.threshold == 27.0
    assert cfg.min_scene_length == 1.5


def test_scene_split_invalid_detector() -> None:
    with pytest.raises(ValidationError):
        SceneSplitConfig(detector="bogus")


def test_event_split_multi_event_types() -> None:
    cfg = EventSplitConfig(
        event_types=("speech", "face"),
        min_event_duration=0.5,
    )
    assert "speech" in cfg.event_types
    assert "face" in cfg.event_types
    assert cfg.min_event_duration == 0.5


def test_keyframe_split_config() -> None:
    cfg = KeyframeSplitConfig(min_gap=2.0, max_keyframes=100)
    assert cfg.min_gap == 2.0
    assert cfg.max_keyframes == 100


def test_output_config_path_normalization() -> None:
    cfg = OutputConfig(output_dir="./out/", filename_template="{base}_{index:04d}{ext}")
    assert cfg.output_dir == "./out/"
    assert "{index:04d}" in cfg.filename_template
