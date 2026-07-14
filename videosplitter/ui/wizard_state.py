"""Shared state passed between wizard screens."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from videosplitter.config import (
    EventSplitConfig,
    KeyframeSplitConfig,
    OutputConfig,
    SceneSplitConfig,
    TimeSplitConfig,
)
from videosplitter.models import SplitMode, VideoInfo


@dataclass
class WizardState:
    """All wizard state, mutated by screens as the user proceeds."""

    source_path: str = ""
    source_info: VideoInfo | None = None
    mode: SplitMode = SplitMode.TIME
    time_config: TimeSplitConfig = field(default_factory=TimeSplitConfig)
    scene_config: SceneSplitConfig = field(default_factory=SceneSplitConfig)
    event_config: EventSplitConfig = field(default_factory=EventSplitConfig)
    keyframe_config: KeyframeSplitConfig = field(default_factory=KeyframeSplitConfig)
    output_config: OutputConfig = field(default_factory=OutputConfig)
    notes: list[str] = field(default_factory=list)

    def active_config(self) -> Any:
        return {
            SplitMode.TIME: self.time_config,
            SplitMode.SCENE: self.scene_config,
            SplitMode.EVENT: self.event_config,
            SplitMode.KEYFRAME: self.keyframe_config,
        }[self.mode]

    def base_name(self) -> str:
        return Path(self.source_path).stem or "output"
