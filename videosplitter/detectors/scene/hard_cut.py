"""Hard-cut detection via PySceneDetect ContentDetector."""

from __future__ import annotations

from datetime import timedelta

from scenedetect import ContentDetector, open_video

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.models import TransitionType, VideoInfo


class HardCutDetector(BaseDetector):
    name = "content"

    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo) -> None:
        super().__init__(config=config, video_info=video_info)
        self.cfg = config

    def detect(self, path: str) -> list[SceneCut]:
        detector = ContentDetector(
            threshold=self.cfg.threshold,
            min_scene_len=int(self.cfg.min_scene_length * self.video_info.fps),
        )
        video = open_video(path)
        scene_list = detector.detect(video)
        out: list[SceneCut] = []
        for scene in scene_list:
            start_tc = scene[0].get_timecode()
            out.append(
                SceneCut(
                    time=timedelta(seconds=start_tc.get_seconds()),
                    kind=TransitionType.HARD_CUT,
                    confidence=min(1.0, self.cfg.threshold / 60.0 + 0.5),
                )
            )
        return out