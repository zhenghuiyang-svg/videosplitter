"""Fade-in / fade-out detection via PySceneDetect ThresholdDetector / AdaptiveDetector."""

from __future__ import annotations

from datetime import timedelta

from scenedetect import AdaptiveDetector, SceneManager, ThresholdDetector, open_video

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.models import TransitionType, VideoInfo


class FadeDetector(BaseDetector):
    """Detect fades by thresholding average frame brightness."""

    name = "threshold"

    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo) -> None:
        super().__init__(config=config, video_info=video_info)
        self.cfg = config

    def _run_detector(self, path: str, detector_cls: type, **kwargs) -> list[SceneCut]:
        video = open_video(path)
        sm = SceneManager()
        sm.add_detector(detector_cls(**kwargs))
        sm.detect_scenes(video)
        scenes = sm.get_scene_list()
        out: list[SceneCut] = []
        for s in scenes:
            tc = s[0]
            seconds = tc.seconds if hasattr(tc, 'seconds') else tc.get_seconds()
            out.append(
                SceneCut(
                    time=timedelta(seconds=seconds),
                    kind=TransitionType.FADE,
                    confidence=0.8,
                )
            )
        return out

    def detect(self, path: str) -> list[SceneCut]:
        min_len = int(self.cfg.min_scene_length * self.video_info.fps)
        cuts: list[SceneCut] = []
        try:
            cuts.extend(self._run_detector(
                path, AdaptiveDetector,
                adaptive_threshold=self.cfg.fade_threshold,
                min_scene_len=min_len,
            ))
        except Exception:
            pass
        try:
            cuts.extend(self._run_detector(
                path, ThresholdDetector,
                threshold=self.cfg.threshold,
                min_scene_len=min_len,
            ))
        except Exception:
            pass
        cuts.sort(key=lambda c: c.time)
        merged: list[SceneCut] = []
        for c in cuts:
            if merged and (c.time - merged[-1].time).total_seconds() < 0.5:
                continue
            merged.append(c)
        return merged