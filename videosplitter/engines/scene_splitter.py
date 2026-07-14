"""Scene-change based splitter."""

from __future__ import annotations

from datetime import timedelta

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import SceneCut
from videosplitter.detectors.scene import get_scene_detector
from videosplitter.engines.base import BaseSplitter
from videosplitter.models import Segment, SplitMetadata, SplitMode, VideoInfo


class SceneSplitter(BaseSplitter):
    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo, **kwargs) -> None:
        super().__init__(config=config, video_info=video_info, **kwargs)
        self.cfg: SceneSplitConfig = config
        self._detector = get_scene_detector(self.cfg.detector, self.cfg, video_info)

    def split(self, path: str) -> SplitMetadata:
        cuts = self._detector.detect(path)
        return self.build_segments_from_cuts(cuts)

    def build_segments_from_cuts(self, cuts: list[SceneCut]) -> SplitMetadata:
        filtered: list[SceneCut] = []
        prev: timedelta | None = None
        for c in sorted(cuts, key=lambda c: c.time):
            if c.time >= self.video_info.duration:
                continue
            if prev is not None and (c.time - prev).total_seconds() < self.cfg.min_scene_length:
                continue
            filtered.append(c)
            prev = c.time
        duration = self.video_info.duration
        boundaries = [c.time for c in filtered]
        segments: list[Segment] = []
        for i, b in enumerate(boundaries):
            start = b
            end = boundaries[i + 1] if i + 1 < len(boundaries) else duration
            if end <= start:
                continue
            segments.append(
                Segment(
                    index=len(segments),
                    start=start,
                    end=end,
                    reason=f"{filtered[i].kind.value} transition",
                    transition=filtered[i].kind,
                    confidence=filtered[i].confidence,
                    thumbnail_time=start + (end - start) / 2,
                )
            )
        if not segments or segments[0].start > timedelta(0):
            head_end = segments[0].start if segments else duration
            segments.insert(
                0,
                Segment(
                    index=0,
                    start=timedelta(0),
                    end=head_end,
                    reason="leading segment",
                    thumbnail_time=timedelta(0),
                ),
            )
        for i, s in enumerate(segments):
            segments[i] = s.model_copy(update={"index": i})
        return self._new_metadata(SplitMode.SCENE, segments=segments)
