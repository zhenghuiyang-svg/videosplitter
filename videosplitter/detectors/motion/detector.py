"""Detect high-motion regions via dense optical flow mean magnitude."""

from __future__ import annotations

from datetime import timedelta

import cv2
import numpy as np

from videosplitter.config import EventSplitConfig
from videosplitter.detectors.base import SceneCut
from videosplitter.io.video_reader import iter_frames_sized
from videosplitter.models import TransitionType, VideoInfo


class MotionDetector:
    """Flag frames where average optical flow magnitude exceeds a threshold."""

    def __init__(self, config: EventSplitConfig, info: VideoInfo) -> None:
        self.config = config
        self.info = info
        self.window = max(1, int(config.motion_window))

    def detect(self, path: str) -> list[SceneCut]:
        info = self.info
        fps = info.fps or 25.0
        sample_fps = min(10.0, fps)
        prev: np.ndarray | None = None
        out: list[SceneCut] = []
        for i, frame in enumerate(iter_frames_sized(path, info.width, info.height, fps=sample_fps)):
            t = timedelta(seconds=i / sample_fps)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (5, 5), 0)
            if prev is not None:
                flow = cv2.calcOpticalFlowFarneback(
                    prev, gray, None,
                    pyr_scale=0.5, levels=2, winsize=11, iterations=2,
                    poly_n=5, poly_sigma=1.1, flags=0,
                )
                mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                mean_mag = float(mag.mean())
                if mean_mag > self.config.motion_threshold:
                    confidence = min(1.0, mean_mag / (self.config.motion_threshold * 4))
                    out.append(SceneCut(time=t, kind=TransitionType.UNKNOWN, confidence=confidence))
            prev = gray
        return out
