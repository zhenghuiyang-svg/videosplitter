"""Time-based splitter: cut every N seconds."""

from __future__ import annotations

from datetime import timedelta

from videosplitter.config import TimeSplitConfig
from videosplitter.engines.base import BaseSplitter
from videosplitter.models import Segment, SplitMetadata, SplitMode, VideoInfo


class TimeSplitter(BaseSplitter):
    def __init__(self, config: TimeSplitConfig, video_info: VideoInfo, **kwargs) -> None:
        super().__init__(config=config, video_info=video_info, **kwargs)
        self.cfg: TimeSplitConfig = config

    def split(self, path: str) -> SplitMetadata:
        return self.build_segments()

    def build_segments(self) -> SplitMetadata:
        duration = self.video_info.duration
        step = timedelta(seconds=self.cfg.segment_duration)
        min_dur = timedelta(seconds=self.cfg.min_segment_duration)
        segments: list[Segment] = []
        t = timedelta(0)
        idx = 0
        while t < duration:
            nxt = min(t + step, duration)
            if (nxt - t) >= min_dur:
                segments.append(
                    Segment(
                        index=idx,
                        start=t,
                        end=nxt,
                        reason=f"time split every {self.cfg.segment_duration:.1f}s",
                    )
                )
                idx += 1
            t = nxt
        return self._new_metadata(SplitMode.TIME, segments=segments)
