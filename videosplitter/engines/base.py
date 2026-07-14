"""BaseSplitter ABC and shared helpers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any

from videosplitter.config import OutputConfig
from videosplitter.models import ErrorMode, SplitMetadata, VideoInfo


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat(timespec="seconds")


class BaseSplitter(ABC):
    """Common interface for all splitter engines."""

    def __init__(
        self,
        config: Any,
        video_info: VideoInfo,
        *,
        output_config: OutputConfig | None = None,
    ) -> None:
        self.config = config
        self.video_info = video_info
        self.output_config = output_config or OutputConfig()

    def _new_metadata(self, mode, segments=None, **extra: Any) -> SplitMetadata:
        if segments is None:
            segments = []
        cfg_dict = (
            self.config.model_dump()
            if hasattr(self.config, "model_dump")
            else dict(self.config.__dict__)
        )
        error_mode_str = getattr(self.config, "error_mode", "tolerant")
        return SplitMetadata(
            source=self.video_info,
            mode=mode,
            error_mode=ErrorMode(error_mode_str),
            created_at=_now_iso(),
            config=cfg_dict,
            segments=segments,
            **extra,
        )

    @abstractmethod
    def split(self, path: str) -> SplitMetadata:
        """Run the full pipeline: detect boundaries, build segments, return metadata."""
