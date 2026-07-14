"""Configuration classes for each split mode and for output handling."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------


class SplitConfigBase(BaseModel):
    """Common configuration for every split mode."""

    model_config = ConfigDict(extra="forbid", frozen=False)

    error_mode: Literal["strict", "tolerant"] = "tolerant"
    language: str = "auto"  # Whisper language hint; "auto" = autodetect
    generate_thumbnails: bool = True
    thumbnail_at: float = 0.5  # fraction within segment


# ---------------------------------------------------------------------------
# Time mode
# ---------------------------------------------------------------------------


class TimeSplitConfig(SplitConfigBase):
    """Fixed-interval time-based splitting."""

    segment_duration: float = Field(default=60.0, gt=0.0, le=36000.0)
    min_segment_duration: float = Field(default=1.0, gt=0.0)
    preserve_keyframes: bool = True
    align_to_keyframes: bool = False


# ---------------------------------------------------------------------------
# Scene mode
# ---------------------------------------------------------------------------


_DETECTORS = ("content", "threshold", "adaptive", "wipe_slide", "dissolve", "transnetv2")


class SceneSplitConfig(SplitConfigBase):
    """Scene-based splitting."""

    detector: str = "content"
    threshold: float = Field(default=27.0, gt=0.0, le=255.0)
    min_scene_length: float = Field(default=1.5, gt=0.0)
    fade_threshold: float = Field(default=3.0, gt=0.0)
    dissolve_window: int = Field(default=15, ge=3, le=120)
    weights: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)

    @field_validator("detector")
    @classmethod
    def _check_detector(cls, v: str) -> str:
        if v not in _DETECTORS:
            raise ValueError(f"detector must be one of {_DETECTORS}, got {v!r}")
        return v


# ---------------------------------------------------------------------------
# Event mode
# ---------------------------------------------------------------------------


class EventSplitConfig(SplitConfigBase):
    """Split on content events: speech, face, text, motion."""

    event_types: tuple[str, ...] = ("speech",)
    min_event_duration: float = Field(default=1.0, gt=0.0)
    merge_gap: float = Field(default=0.5, ge=0.0)
    speech_model: str = "base"  # faster-whisper model size
    speech_device: str = "auto"  # "auto", "cpu", "cuda"
    face_min_size: int = Field(default=60, ge=20)
    ocr_languages: tuple[str, ...] = ("en",)
    motion_threshold: float = Field(default=8.0, gt=0.0)
    motion_window: int = Field(default=5, ge=1, le=60)


# ---------------------------------------------------------------------------
# Keyframe mode
# ---------------------------------------------------------------------------


class KeyframeSplitConfig(SplitConfigBase):
    """Split at I-frames only, no re-encoding."""

    min_gap: float = Field(default=2.0, ge=0.0)
    max_keyframes: int = Field(default=10_000, ge=1)
    scene_change_only: bool = False
    scene_threshold: float = Field(default=27.0, gt=0.0, le=255.0)


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


class OutputConfig(BaseModel):
    """Where and how to write output clips and metadata."""

    model_config = ConfigDict(extra="forbid")

    output_dir: str = "./output"
    filename_template: str = "{base}_{index:04d}{ext}"
    overwrite: bool = False
    write_metadata: bool = True
    metadata_filename: str = "{base}_metadata.json"
    write_thumbnails: bool = True
    thumbnail_format: str = "jpg"
    thumbnail_width: int = Field(default=320, ge=16, le=4096)
    ffmpeg_loglevel: str = "error"
    copy_codec: bool = True

    @field_validator("thumbnail_format")
    @classmethod
    def _check_format(cls, v: str) -> str:
        v = v.lower()
        if v not in {"jpg", "jpeg", "png", "webp"}:
            raise ValueError(f"unsupported thumbnail format: {v}")
        return v
