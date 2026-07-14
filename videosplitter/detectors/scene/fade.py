"""Fade-in / fade-out detection via PySceneDetect ThresholdDetector / AdaptiveDetector."""

from __future__ import annotations

from datetime import timedelta

from scenedetect import AdaptiveDetector, ThresholdDetector, open_video

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.models import TransitionType, VideoInfo


class FadeDetector(BaseDetector):
    """Detect fades by thresholding average frame brightness."""

    name = "threshold"

    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo) -> None:
        super().__init__(config=config, video_info=video_info)
        self.cfg = config

    def detect(self, path: str) -> list[SceneCut]:
        adaptive = AdaptiveDetector(
            adaptive_threshold=self.cfg.fade_threshold,
            min_scene_len=int(self.cfg.min_scene_length * self.video_info.fps),
        )
        threshold = ThresholdDetector(
            threshold=self.cfg.threshold,
            min_scene_len=int(self.cfg.min_scene_length * self.video_info.fps),
        )
        video = open_video(path)
        cuts: list[SceneCut] = []
        for det, kind in ((adaptive, TransitionType.FADE), (threshold, TransitionType.FADE)):
            try:
                scenes = det.detect(video)
            except Exception:
                continue
            for s in scenes:
                cuts.append(
                    SceneCut(
                        time=timedelta(seconds=s[0].get_timecode().get_seconds()),
                        kind=kind,
                        confidence=0.8,
                    )
                )
        cuts.sort(key=lambda c: c.time)
        merged: list[SceneCut] = []
        for c in cuts:
            if merged and (c.time - merged[-1].time).total_seconds() < 0.5:
                continue
            merged.append(c)
        return merged