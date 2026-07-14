"""Wipe and slide transition detection via optical flow analysis."""

from __future__ import annotations

from datetime import timedelta

import cv2
import numpy as np

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.io.video_reader import iter_frames_sized
from videosplitter.models import TransitionType, VideoInfo


class WipeSlideDetector(BaseDetector):
    """Detect wipes and slides using dense optical flow magnitude histogram."""

    name = "wipe_slide"

    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo) -> None:
        super().__init__(config=config, video_info=video_info)
        self.cfg = config

    def detect(self, path: str) -> list[SceneCut]:
        info = self.video_info
        fps = info.fps or 25.0
        cuts: list[SceneCut] = []
        prev_gray: np.ndarray | None = None
        step = max(1, int(fps * 0.1))  # 100ms between samples
        frame_iter = iter_frames_sized(path, info.width, info.height, fps=fps)
        for i, frame in enumerate(frame_iter):
            t = timedelta(seconds=i / fps)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if prev_gray is not None and i % step == 0:
                flow = cv2.calcOpticalFlowFarneback(
                    prev_gray, gray, None,
                    pyr_scale=0.5, levels=3, winsize=15, iterations=3,
                    poly_n=5, poly_sigma=1.2, flags=0,
                )
                mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                hist, _ = np.histogram(ang.ravel(), bins=36, range=(0, 2 * np.pi), weights=mag.ravel())
                peak_ratio = hist.max() / max(1.0, hist.sum())
                if peak_ratio > 0.55 and mag.mean() > 5.0:
                    kind = TransitionType.WIPE if hist.std() > 0.05 else TransitionType.SLIDE
                    confidence = min(1.0, peak_ratio)
                    cuts.append(SceneCut(time=t, kind=kind, confidence=confidence))
            prev_gray = gray
        return cuts