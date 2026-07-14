"""Content-event based splitter (speech, face, text, motion)."""

from __future__ import annotations

from datetime import timedelta

from videosplitter.config import EventSplitConfig
from videosplitter.engines.base import BaseSplitter
from videosplitter.models import (
    EventType,
    Segment,
    SpeechSegment,
    SplitMetadata,
    SplitMode,
    VideoInfo,
)
from videosplitter.utils.logging import get_logger

log = get_logger(__name__)


Event = tuple[EventType, timedelta, timedelta, float, str]


class EventSplitter(BaseSplitter):
    def __init__(self, config: EventSplitConfig, video_info: VideoInfo, **kwargs) -> None:
        super().__init__(config=config, video_info=video_info, **kwargs)
        self.cfg: EventSplitConfig = config

    def split(self, path: str) -> SplitMetadata:
        events: list[Event] = []
        for et in self.cfg.event_types:
            try:
                if et == EventType.SPEECH.value:
                    from videosplitter.detectors.speech.whisper import WhisperDetector
                    detector = WhisperDetector(self.cfg, self.video_info)
                    for s in detector.detect(path):
                        events.append((EventType.SPEECH, s.start, s.end, s.confidence, s.text))
                elif et == EventType.FACE.value:
                    from videosplitter.detectors.face.detector import FaceDetector
                    detector = FaceDetector(self.cfg, self.video_info)
                    for t in detector.detect(path):
                        events.append((EventType.FACE, t.start, t.end, 0.8, t.label))
                elif et == EventType.TEXT.value:
                    from videosplitter.detectors.ocr.detector import OCRDetector
                    detector = OCRDetector(self.cfg, self.video_info)
                    for r in detector.detect(path):
                        events.append((EventType.TEXT, r.start, r.end, r.confidence, r.text))
                elif et == EventType.MOTION.value:
                    from videosplitter.detectors.motion.detector import MotionDetector
                    detector = MotionDetector(self.cfg, self.video_info)
                    for c in detector.detect(path):
                        events.append(
                            (EventType.MOTION, c.time, c.time + timedelta(seconds=1), c.confidence, "")
                        )
            except Exception as exc:
                if self.cfg.error_mode == "strict":
                    raise
                log.warning("detector %s failed: %s", et, exc)
        events.sort(key=lambda e: e[1])
        return self._build(events)

    def build_segments_from_speech(self, items: list[SpeechSegment]) -> SplitMetadata:
        return self._build(
            [(EventType.SPEECH, s.start, s.end, s.confidence, s.text) for s in items]
        )

    def _build(self, events: list[Event]) -> SplitMetadata:
        merged: list[Event] = []
        for ev in events:
            if merged and (ev[1] - merged[-1][2]).total_seconds() <= self.cfg.merge_gap:
                prev = merged[-1]
                merged[-1] = (
                    prev[0],
                    prev[1],
                    max(prev[2], ev[2]),
                    max(prev[3], ev[3]),
                    prev[4] or ev[4],
                )
            else:
                merged.append(ev)
        segments: list[Segment] = []
        for kind, start, end, conf, desc in merged:
            if (end - start).total_seconds() < self.cfg.min_event_duration:
                continue
            segments.append(
                Segment(
                    index=len(segments),
                    start=start,
                    end=end,
                    reason=f"{kind.value} event",
                    confidence=conf,
                    description=desc,
                    thumbnail_time=start + (end - start) / 2,
                )
            )
        for i, s in enumerate(segments):
            segments[i] = s.model_copy(update={"index": i})
        return self._new_metadata(SplitMode.EVENT, segments=segments)
