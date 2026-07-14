"""Dissolve detection using a bell-curve inter-frame difference signature."""

from __future__ import annotations

from datetime import timedelta

import cv2
import numpy as np

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.io.video_reader import iter_frames_sized
from videosplitter.models import TransitionType, VideoInfo


class DissolveDetector(BaseDetector):
    """A dissolve has a symmetric rise-and-fall of inter-frame difference.

    We compute the per-frame mean absolute difference (MAD) over a sliding window
    and flag a cut when the window's MAD has a single peak in the middle.
    """

    name = "dissolve"

    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo) -> None:
        super().__init__(config=config, video_info=video_info)
        self.cfg = config

    def detect(self, path: str) -> list[SceneCut]:
        info = self.video_info
        fps = info.fps or 25.0
        window = int(self.cfg.dissolve_window)
        diffs: list[tuple[timedelta, float]] = []
        prev: np.ndarray | None = None
        i = 0
        for frame in iter_frames_sized(path, info.width, info.height, fps=fps):
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if prev is not None:
                mad = float(np.mean(cv2.absdiff(prev, gray)))
                diffs.append((timedelta(seconds=i / fps), mad))
            prev = gray
            i += 1
        cuts: list[SceneCut] = []
        for j in range(window, len(diffs) - window):
            seg = [d for _, d in diffs[j - window : j + window + 1]]
            mid = len(seg) // 2
            peak = seg[mid]
            if peak <= 0:
                continue
            left = seg[:mid]
            right = seg[mid + 1 :]
            if not left or not right:
                continue
            if peak > max(left) and peak > max(right) and peak > self.cfg.threshold * 0.1:
                confidence = min(1.0, peak / (sum(seg) + 1e-6) * 2)
                cuts.append(
                    SceneCut(
                        time=diffs[j][0],
                        kind=TransitionType.DISSOLVE,
                        confidence=confidence,
                    )
                )
        return cuts
