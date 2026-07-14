"""Face detection via OpenCV Haar cascades (fast) with optional face_recognition refinement."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import cv2
import numpy as np

from videosplitter.config import EventSplitConfig
from videosplitter.io.video_reader import iter_frames_sized
from videosplitter.models import FaceTrack, VideoInfo
from videosplitter.utils.logging import get_logger

log = get_logger(__name__)


def _default_cascade_path() -> str:
    """Return the path to OpenCV's bundled haarcascade_frontalface_default.xml."""
    pkg = Path(cv2.__file__).parent / "data"
    candidate = pkg / "haarcascade_frontalface_default.xml"
    if candidate.exists():
        return str(candidate)
    raise FileNotFoundError("OpenCV Haar cascade not found")


class FaceDetector:
    """Detect face-presence regions in a video."""

    def __init__(self, config: EventSplitConfig, info: VideoInfo) -> None:
        self.config = config
        self.info = info
        path = _default_cascade_path()
        self.cascade = cv2.CascadeClassifier(path)
        if self.cascade.empty():
            raise RuntimeError("failed to load Haar cascade")

    def detect(self, path: str) -> list[FaceTrack]:
        info = self.info
        fps = info.fps or 25.0
        sample_fps = min(5.0, fps)
        tracks: list[FaceTrack] = []
        current_start: timedelta | None = None
        last_seen: timedelta | None = None
        first_box: tuple[int, int, int, int] = (0, 0, 0, 0)
        for i, frame in enumerate(iter_frames_sized(path, info.width, info.height, fps=sample_fps)):
            t = timedelta(seconds=i / sample_fps)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)
            big = [
                f for f in faces
                if f[2] >= self.config.face_min_size and f[3] >= self.config.face_min_size
            ]
            if big:
                if current_start is None:
                    current_start = t
                    x, y, w, h = big[0]
                    first_box = (int(x), int(y), int(x + w), int(y + h))
                last_seen = t
            else:
                if current_start is not None and last_seen is not None:
                    if (last_seen - current_start).total_seconds() >= self.config.min_event_duration:
                        tracks.append(
                            FaceTrack(
                                start=current_start,
                                end=last_seen,
                                first_seen_box=first_box,
                            )
                        )
                current_start = None
                last_seen = None
        if current_start is not None and last_seen is not None:
            if (last_seen - current_start).total_seconds() >= self.config.min_event_duration:
                tracks.append(FaceTrack(start=current_start, end=last_seen, first_seen_box=first_box))
        return tracks
