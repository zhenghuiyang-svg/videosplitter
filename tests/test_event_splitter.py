"""Tests for EventSplitter."""

from __future__ import annotations

from datetime import timedelta

from videosplitter.config import EventSplitConfig
from videosplitter.engines.event_splitter import EventSplitter
from videosplitter.models import SpeechSegment, SplitMode, VideoInfo


def test_event_splitter_from_speech() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=True,
    )
    cfg = EventSplitConfig(event_types=("speech",), min_event_duration=1.0)
    splitter = EventSplitter(cfg, info)
    speech = [
        SpeechSegment(start=timedelta(seconds=2), end=timedelta(seconds=4), text="hi", confidence=0.9),
        SpeechSegment(start=timedelta(seconds=6), end=timedelta(seconds=8), text="bye", confidence=0.8),
    ]
    meta = splitter.build_segments_from_speech(speech)
    assert meta.mode == SplitMode.EVENT
    assert len(meta.segments) == 2
    assert meta.segments[0].description == "hi"


def test_event_splitter_merges_close_events() -> None:
    info = VideoInfo(
        path="x", duration=timedelta(seconds=10), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=True,
    )
    cfg = EventSplitConfig(event_types=("speech",), min_event_duration=1.0, merge_gap=1.0)
    splitter = EventSplitter(cfg, info)
    speech = [
        SpeechSegment(start=timedelta(seconds=1), end=timedelta(seconds=2), text="a", confidence=0.9),
        SpeechSegment(start=timedelta(seconds=2.5), end=timedelta(seconds=3.5), text="b", confidence=0.9),
    ]
    meta = splitter.build_segments_from_speech(speech)
    assert len(meta.segments) == 1
