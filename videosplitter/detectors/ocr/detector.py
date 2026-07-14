"""EasyOCR-based on-screen text detection."""

from __future__ import annotations

from datetime import timedelta

from videosplitter.config import EventSplitConfig
from videosplitter.io.video_reader import iter_frames_sized
from videosplitter.models import TextRegion, VideoInfo
from videosplitter.utils.logging import get_logger

log = get_logger(__name__)


class OCRDetector:
    """Detect on-screen text regions."""

    def __init__(self, config: EventSplitConfig, info: VideoInfo) -> None:
        self.config = config
        self.info = info
        self.lang_list = list(config.ocr_languages) or ["en"]
        self._reader = None

    def _load(self) -> None:
        if self._reader is not None:
            return
        import easyocr
        log.info("loading EasyOCR for languages=%s", self.lang_list)
        self._reader = easyocr.Reader(self.lang_list, gpu=False)

    def detect(self, path: str) -> list[TextRegion]:
        self._load()
        assert self._reader is not None
        info = self.info
        fps = info.fps or 25.0
        sample_fps = min(2.0, fps)
        regions: list[TextRegion] = []
        prev_text: str | None = None
        region_start: timedelta | None = None
        for i, frame in enumerate(iter_frames_sized(path, info.width, info.height, fps=sample_fps)):
            t = timedelta(seconds=i / sample_fps)
            result = self._reader.readtext(frame)
            if not result:
                if region_start is not None and prev_text is not None:
                    regions.append(
                        TextRegion(
                            start=region_start,
                            end=t,
                            text=prev_text,
                            bbox=(0, 0, info.width, info.height),
                            confidence=0.7,
                        )
                    )
                    region_start = None
                    prev_text = None
                continue
            text_concat = " ".join(r[1] for r in result)
            if text_concat != prev_text:
                if region_start is not None and prev_text is not None:
                    regions.append(
                        TextRegion(
                            start=region_start,
                            end=t,
                            text=prev_text,
                            bbox=(0, 0, info.width, info.height),
                            confidence=0.7,
                        )
                    )
                region_start = t
                prev_text = text_concat
        if region_start is not None and prev_text is not None:
            regions.append(
                TextRegion(
                    start=region_start,
                    end=timedelta(seconds=info.duration.total_seconds()),
                    text=prev_text,
                    bbox=(0, 0, info.width, info.height),
                    confidence=0.7,
                )
            )
        return regions
