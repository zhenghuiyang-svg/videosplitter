"""Scene-change detectors and a factory function."""

from __future__ import annotations

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector
from videosplitter.models import VideoInfo

from .dissolve import DissolveDetector
from .fade import FadeDetector
from .hard_cut import HardCutDetector
from .transnetv2 import TransNetV2Detector
from .wipe_slide import WipeSlideDetector


_REGISTRY: dict[str, type[BaseDetector]] = {
    "content": HardCutDetector,
    "threshold": FadeDetector,
    "adaptive": FadeDetector,
    "wipe_slide": WipeSlideDetector,
    "dissolve": DissolveDetector,
    "transnetv2": TransNetV2Detector,
}


def get_scene_detector(name: str, config: SceneSplitConfig, info: VideoInfo) -> BaseDetector:
    """Instantiate the detector for ``name``."""
    if name not in _REGISTRY:
        raise ValueError(f"unknown scene detector: {name!r}")
    return _REGISTRY[name](config=config, video_info=info)


__all__ = [
    "BaseDetector",
    "HardCutDetector",
    "FadeDetector",
    "WipeSlideDetector",
    "DissolveDetector",
    "TransNetV2Detector",
    "get_scene_detector",
]