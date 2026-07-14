"""TransNetV2 scene-cut detector (ONNX runtime)."""

from __future__ import annotations

import urllib.request
from datetime import timedelta
from pathlib import Path

import cv2
import numpy as np

from videosplitter.config import SceneSplitConfig
from videosplitter.detectors.base import BaseDetector, SceneCut
from videosplitter.io.video_reader import iter_frames_sized
from videosplitter.models import TransitionType, VideoInfo
from videosplitter.utils.logging import get_logger

log = get_logger(__name__)

_TRANSNET_URL = (
    "https://github.com/soCzech/TransNetV2/raw/main/inference/model/transnetv2.onnx"
)
_TRANSNET_PATH = Path.home() / ".cache" / "videosplitter" / "transnetv2.onnx"


def _ensure_model() -> Path:
    if _TRANSNET_PATH.exists():
        return _TRANSNET_PATH
    _TRANSNET_PATH.parent.mkdir(parents=True, exist_ok=True)
    log.info("downloading TransNetV2 model to %s", _TRANSNET_PATH)
    urllib.request.urlretrieve(_TRANSNET_URL, _TRANSNET_PATH)  # noqa: S310
    return _TRANSNET_PATH


class TransNetV2Detector(BaseDetector):
    """Deep-learning scene cut detector."""

    name = "transnetv2"

    def __init__(self, config: SceneSplitConfig, video_info: VideoInfo) -> None:
        super().__init__(config=config, video_info=video_info)
        self.cfg = config
        self._sess = None  # lazy

    def _load(self) -> None:
        try:
            import onnxruntime as ort
        except ImportError as exc:
            raise RuntimeError(
                "TransNetV2Detector requires onnxruntime. Install with: pip install onnxruntime"
            ) from exc
        path = _ensure_model()
        self._sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])

    def detect(self, path: str) -> list[SceneCut]:
        if self._sess is None:
            self._load()
        assert self._sess is not None
        info = self.video_info
        frames: list[np.ndarray] = []
        for f in iter_frames_sized(path, info.width, info.height, fps=25.0):
            small = cv2.resize(f, (48, 27))
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
            frames.append(rgb)
        if not frames:
            return []
        batch = np.stack(frames, axis=0).transpose(3, 0, 1, 2)[None, ...]
        outputs = self._sess.run(None, {"input": batch})
        preds = outputs[0][0, 0]
        cuts: list[SceneCut] = []
        for idx, p in enumerate(preds):
            if p > 0.5:
                cuts.append(
                    SceneCut(
                        time=timedelta(seconds=idx / 25.0),
                        kind=TransitionType.HARD_CUT,
                        confidence=float(p),
                    )
                )
        return cuts