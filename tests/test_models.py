"""Tests for data models."""

from __future__ import annotations

import json
from datetime import timedelta

import pytest

from videosplitter.models import (
    ErrorMode,
    EventType,
    FaceTrack,
    Segment,
    SpeechSegment,
    SplitMetadata,
    SplitMode,
    TextRegion,
    TransitionType,
    VideoInfo,
)


def test_video_info_roundtrip() -> None:
    info = VideoInfo(
        path="/tmp/x.mp4",
        duration=timedelta(seconds=120),
        width=1920,
        height=1080,
        fps=30.0,
        codec="h264",
        container="mp4",
        bitrate=5_000_000,
        has_audio=True,
    )
    data = info.model_dump()
    restored = VideoInfo.model_validate(data)
    assert restored == info


def test_segment_minimum_duration() -> None:
    with pytest.raises(ValueError):
        Segment(
            index=0,
            start=timedelta(seconds=10),
            end=timedelta(seconds=10),  # zero duration
            reason="test",
        )


def test_segment_index_unique_per_metadata() -> None:
    meta = SplitMetadata(
        source=VideoInfo(
            path="x.mp4",
            duration=timedelta(seconds=10),
            width=640,
            height=480,
            fps=30.0,
            codec="h264",
            container="mp4",
            bitrate=1_000_000,
            has_audio=False,
        ),
        mode=SplitMode.TIME,
        segments=[
            Segment(index=0, start=timedelta(0), end=timedelta(seconds=5), reason="t"),
            Segment(index=1, start=timedelta(seconds=5), end=timedelta(seconds=10), reason="t"),
        ],
    )
    assert len(meta.segments) == 2
    assert meta.segments[0].end == meta.segments[1].start


def test_split_metadata_json_serializable() -> None:
    meta = SplitMetadata(
        source=VideoInfo(
            path="x.mp4",
            duration=timedelta(seconds=2),
            width=320,
            height=240,
            fps=25.0,
            codec="h264",
            container="mp4",
            bitrate=500_000,
            has_audio=False,
        ),
        mode=SplitMode.SCENE,
        segments=[
            Segment(
                index=0,
                start=timedelta(0),
                end=timedelta(seconds=1),
                reason="hard cut",
                transition=TransitionType.HARD_CUT,
                confidence=0.92,
            )
        ],
    )
    text = meta.model_dump_json()
    data = json.loads(text)
    assert data["mode"] == "scene"
    assert data["segments"][0]["transition"] == "hard_cut"
    assert data["segments"][0]["confidence"] == 0.92


def test_enums_have_expected_values() -> None:
    assert SplitMode.TIME.value == "time"
    assert SplitMode.SCENE.value == "scene"
    assert SplitMode.EVENT.value == "event"
    assert SplitMode.KEYFRAME.value == "keyframe"
    assert TransitionType.HARD_CUT.value == "hard_cut"
    assert TransitionType.FADE.value == "fade"
    assert TransitionType.WIPE.value == "wipe"
    assert TransitionType.SLIDE.value == "slide"
    assert TransitionType.DISSOLVE.value == "dissolve"
    assert EventType.SPEECH.value == "speech"
    assert EventType.FACE.value == "face"
    assert EventType.TEXT.value == "text"
    assert EventType.MOTION.value == "motion"
    assert ErrorMode.STRICT.value == "strict"
    assert ErrorMode.TOLERANT.value == "tolerant"


def test_face_track_serialization() -> None:
    track = FaceTrack(
        start=timedelta(0),
        end=timedelta(seconds=3),
        first_seen_box=(10, 20, 100, 120),
    )
    data = track.model_dump()
    assert data["first_seen_box"] == [10, 20, 100, 120]


def test_text_region_serialization() -> None:
    region = TextRegion(
        start=timedelta(0),
        end=timedelta(seconds=2),
        text="Hello world",
        bbox=(0, 0, 200, 50),
        confidence=0.88,
    )
    assert region.text == "Hello world"
    assert region.confidence == 0.88


def test_speech_segment_with_language() -> None:
    seg = SpeechSegment(
        start=timedelta(0),
        end=timedelta(seconds=4),
        text="Hello there",
        language="en",
        confidence=0.95,
    )
    assert seg.language == "en"
