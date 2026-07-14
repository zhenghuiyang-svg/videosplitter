"""Hard-cut detection via PySceneDetect ContentDetector."""

from __future__ import annotations

from datetime import timedelta

from scenedetect import ContentDetector, SceneManager, open_video

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.models import TransitionType, VideoInfo


class HardCutDetector(BaseDetector):
    name = "content"

    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo) -> None:
        super().__init__(config=config, video_info=video_info)
        self.cfg = config

    def detect(self, path: str) -> list[SceneCut]:
        video = open_video(path)
        scene_manager = SceneManager()
        scene_manager.add_detector(
            ContentDetector(
                threshold=self.cfg.threshold,
                min_scene_len=int(self.cfg.min_scene_length * self.video_info.fps),
            )
        )
        scene_manager.detect_scenes(video)
        scene_list = scene_manager.get_scene_list()
        out: list[SceneCut] = []
        for scene in scene_list:
            start_tc = scene[0]
            seconds = start_tc.seconds if hasattr(start_tc, 'seconds') else start_tc.get_seconds()
            out.append(
                SceneCut(
                    time=timedelta(seconds=seconds),
                    kind=TransitionType.HARD_CUT,
                    confidence=min(1.0, self.cfg.threshold / 60.0 + 0.5),
                )
            )
        return out