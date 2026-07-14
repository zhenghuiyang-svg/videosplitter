"""Core data models for VideoSplitter.

All times are stored as `datetime.timedelta` for clarity and safety. JSON
serialization converts to seconds (float).
"""

from __future__ import annotations

import json
from datetime import timedelta
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class SplitMode(str, Enum):
    """How to decide where to cut a video."""

    TIME = "time"
    SCENE = "scene"
    EVENT = "event"
    KEYFRAME = "keyframe"


class TransitionType(str, Enum):
    """Scene transition kind detected by a scene detector."""

    HARD_CUT = "hard_cut"
    FADE = "fade"
    WIPE = "wipe"
    SLIDE = "slide"
    DISSOLVE = "dissolve"
    UNKNOWN = "unknown"


class EventType(str, Enum):
    """Content event kinds that drive event-mode splitting."""

    SPEECH = "speech"
    FACE = "face"
    TEXT = "text"
    MOTION = "motion"


class ErrorMode(str, Enum):
    """How to handle detector failures."""

    STRICT = "strict"
    TOLERANT = "tolerant"


# ---------------------------------------------------------------------------
# Source video
# ---------------------------------------------------------------------------


class VideoInfo(BaseModel):
    """Metadata about the source video, gathered by ffprobe."""

    model_config = ConfigDict(frozen=False)

    path: str
    duration: timedelta
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    fps: float = Field(gt=0.0)
    codec: str
    container: str
    bitrate: int = Field(ge=0)
    has_audio: bool


# ---------------------------------------------------------------------------
# Output segments
# ---------------------------------------------------------------------------


class Segment(BaseModel):
    """One output clip produced by a splitter."""

    model_config = ConfigDict(frozen=False)

    index: int = Field(ge=0)
    start: timedelta
    end: timedelta
    reason: str
    transition: TransitionType = TransitionType.UNKNOWN
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    thumbnail_time: timedelta | None = None
    description: str = ""

    @model_validator(mode="after")
    def _check_duration(self) -> Segment:
        if self.end <= self.start:
            raise ValueError(f"segment end ({self.end}) must be after start ({self.start})")
        return self


# ---------------------------------------------------------------------------
# Detector intermediate results
# ---------------------------------------------------------------------------


class SpeechSegment(BaseModel):
    """A spoken passage detected by VAD or Whisper."""

    start: timedelta
    end: timedelta
    text: str = ""
    language: str = "auto"
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class FaceTrack(BaseModel):
    """A continuous face appearance."""

    start: timedelta
    end: timedelta
    first_seen_box: tuple[int, int, int, int] = (0, 0, 0, 0)
    label: str = "unknown"


class TextRegion(BaseModel):
    """An on-screen text region detected by OCR."""

    start: timedelta
    end: timedelta
    text: str
    bbox: tuple[int, int, int, int] = (0, 0, 0, 0)
    confidence: float = Field(ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Top-level metadata for one split job
# ---------------------------------------------------------------------------


class SplitMetadata(BaseModel):
    """All info needed to reproduce a split job."""

    model_config = ConfigDict(frozen=False)

    schema_version: int = 1
    created_at: str = ""
    source: VideoInfo
    mode: SplitMode
    error_mode: ErrorMode = ErrorMode.TOLERANT
    segments: list[Segment] = Field(default_factory=list)
    config: dict[str, Any] = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)

    @field_validator("segments")
    @classmethod
    def _validate_indices(cls, v: list[Segment]) -> list[Segment]:
        indices = [s.index for s in v]
        if len(set(indices)) != len(indices):
            raise ValueError(f"duplicate segment indices: {indices}")
        return v

    def to_json(self, indent: int = 2) -> str:
        """Serialize to JSON. Timedeltas become seconds (float)."""
        payload = self._json_payload()
        return json.dumps(payload, indent=indent, ensure_ascii=False)

    def to_json_file(self, path: str, indent: int = 2) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.to_json(indent=indent))
            fh.write("\n")

    def _json_payload(self) -> dict[str, Any]:
        def _td(t: timedelta) -> float:
            return round(t.total_seconds(), 6)

        return {
            "schema_version": self.schema_version,
            "created_at": self.created_at,
            "source": {
                "path": self.source.path,
                "duration_seconds": _td(self.source.duration),
                "width": self.source.width,
                "height": self.source.height,
                "fps": self.source.fps,
                "codec": self.source.codec,
                "container": self.source.container,
                "bitrate": self.source.bitrate,
                "has_audio": self.source.has_audio,
            },
            "mode": self.mode.value,
            "error_mode": self.error_mode.value,
            "config": self.config,
            "notes": self.notes,
            "segments": [
                {
                    "index": s.index,
                    "start_seconds": _td(s.start),
                    "end_seconds": _td(s.end),
                    "duration_seconds": _td(s.end - s.start),
                    "reason": s.reason,
                    "transition": s.transition.value,
                    "confidence": s.confidence,
                    "thumbnail_seconds": _td(s.thumbnail_time) if s.thumbnail_time else None,
                    "description": s.description,
                }
                for s in self.segments
            ],
        }
