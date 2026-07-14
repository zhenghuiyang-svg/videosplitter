"""Splitter engines. One per split mode. A common ABC + factory."""

from __future__ import annotations

from videosplitter.config import (
    EventSplitConfig,
    KeyframeSplitConfig,
    OutputConfig,
    SceneSplitConfig,
    TimeSplitConfig,
)
from videosplitter.models import SplitMetadata, SplitMode, VideoInfo

from .base import BaseSplitter
from .event_splitter import EventSplitter
from .keyframe_splitter import KeyframeSplitter
from .scene_splitter import SceneSplitter
from .time_splitter import TimeSplitter


def get_splitter(
    mode: SplitMode,
    config: TimeSplitConfig | SceneSplitConfig | EventSplitConfig | KeyframeSplitConfig,
    video_info: VideoInfo,
    *,
    output_config: OutputConfig | None = None,
) -> BaseSplitter:
    """Return the splitter instance for ``mode``."""
    cls = {
        SplitMode.TIME: TimeSplitter,
        SplitMode.SCENE: SceneSplitter,
        SplitMode.EVENT: EventSplitter,
        SplitMode.KEYFRAME: KeyframeSplitter,
    }[mode]
    return cls(config=config, video_info=video_info, output_config=output_config)


__all__ = [
    "BaseSplitter",
    "EventSplitter",
    "KeyframeSplitter",
    "SceneSplitter",
    "TimeSplitter",
    "get_splitter",
]
