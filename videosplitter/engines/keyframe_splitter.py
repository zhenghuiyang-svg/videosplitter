"""Keyframe-based splitter. Cuts at I-frame boundaries (no re-encoding)."""

from __future__ import annotations

from datetime import timedelta

from videosplitter.config import KeyframeSplitConfig
from videosplitter.engines.base import BaseSplitter
from videosplitter.io.video_reader import read_keyframes
from videosplitter.models import Segment, SplitMetadata, SplitMode, VideoInfo


class KeyframeSplitter(BaseSplitter):
    def __init__(self, config: KeyframeSplitConfig, video_info: VideoInfo, **kwargs) -> None:
        super().__init__(config=config, video_info=video_info, **kwargs)
        self.cfg: KeyframeSplitConfig = config

    def split(self, path: str) -> SplitMetadata:
        kfs = read_keyframes(path)
        return self.build_segments_from_keyframes(kfs)

    def build_segments_from_keyframes(self, keyframes: list[timedelta]) -> SplitMetadata:
        min_gap = timedelta(seconds=self.cfg.min_gap)
        # De-duplicate and enforce min_gap
        sorted_kfs = sorted(set(keyframes))
        kept: list[timedelta] = []
        for k in sorted_kfs:
            if k >= self.video_info.duration:
                continue
            if not kept or (k - kept[-1]) >= min_gap:
                kept.append(k)
        if not kept or kept[0] > timedelta(0):
            kept.insert(0, timedelta(0))
        segments: list[Segment] = []
        for i, k in enumerate(kept):
            start = k
            end = kept[i + 1] if i + 1 < len(kept) else self.video_info.duration
            if end <= start:
                continue
            segments.append(
                Segment(
                    index=len(segments),
                    start=start,
                    end=end,
                    reason="keyframe boundary",
                    thumbnail_time=start,
                )
            )
        for i, s in enumerate(segments):
            segments[i] = s.model_copy(update={"index": i})
        return self._new_metadata(SplitMode.KEYFRAME, segments=segments)
