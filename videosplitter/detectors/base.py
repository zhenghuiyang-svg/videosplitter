"""Abstract base for all detector classes."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import timedelta
from typing import Iterable

from videosplitter.models import TransitionType


@dataclass(frozen=True)
class SceneCut:
    """A single scene boundary detected at ``time``."""

    time: timedelta
    kind: TransitionType
    confidence: float = 1.0


@dataclass(frozen=True)
class DetectionResult:
    """Generic result of running a detector over a video."""

    label: str
    items: Iterable[object]


class BaseDetector(ABC):
    """Base class for all video-content detectors."""

    name: str = "base"

    def __init__(self, config: object, video_info: object) -> None:
        self.config = config
        self.video_info = video_info

    @abstractmethod
    def detect(self, path: str) -> list[SceneCut]:
        """Run detection and return the list of scene cuts."""

    def close(self) -> None:  # noqa: B027
        """Release any resources. Default no-op."""
        return None