"""Tests for utility helpers."""

from __future__ import annotations

import json
import logging
import shutil
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from videosplitter.utils.timecode import seconds_to_timecode, timecode_to_seconds
from videosplitter.utils.ffmpeg import find_ffmpeg, find_ffprobe, get_video_info, run_ffmpeg
from videosplitter.utils.logging import get_logger, setup_logging


# ---------------------------------------------------------------------------
# timecode
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "seconds,expected",
    [
        (0.0, "00:00:00.000"),
        (1.5, "00:00:01.500"),
        (61.25, "00:01:01.250"),
        (3661.123, "01:01:01.123"),
        (86399.999, "23:59:59.999"),
    ],
)
def test_seconds_to_timecode(seconds: float, expected: str) -> None:
    assert seconds_to_timecode(seconds) == expected


@pytest.mark.parametrize(
    "tc,expected",
    [
        ("00:00:00.000", 0.0),
        ("00:00:01.500", 1.5),
        ("00:01:01.250", 61.25),
        ("01:01:01.123", 3661.123),
        ("00:00:01", 1.0),
        ("00:00:01.5", 1.5),
    ],
)
def test_timecode_to_seconds(tc: str, expected: float) -> None:
    assert timecode_to_seconds(tc) == pytest.approx(expected, abs=1e-3)


def test_invalid_timecode_raises() -> None:
    with pytest.raises(ValueError):
        timecode_to_seconds("not a timecode")


def test_timecode_roundtrip() -> None:
    s = 1234.567
    assert timecode_to_seconds(seconds_to_timecode(s)) == pytest.approx(s, abs=1e-3)


# ---------------------------------------------------------------------------
# ffmpeg
# ---------------------------------------------------------------------------


def test_find_ffmpeg_searches_bundled_first(tmp_path: Path) -> None:
    bundled = tmp_path / "ffmpeg"
    bundled.write_bytes(b"")
    with patch("videosplitter.utils.ffmpeg._candidate_paths", return_value=[bundled]):
        assert find_ffmpeg() == bundled


def test_find_ffmpeg_falls_back_to_path(tmp_path: Path) -> None:
    fake = tmp_path / "ffmpeg"
    fake.write_bytes(b"")
    with patch("videosplitter.utils.ffmpeg._candidate_paths", return_value=[]):
        with patch("videosplitter.utils.ffmpeg.shutil.which", return_value=str(fake)):
            path = find_ffmpeg()
    assert Path(path) == fake


def test_find_ffmpeg_raises_when_missing(tmp_path: Path) -> None:
    with patch("videosplitter.utils.ffmpeg._candidate_paths", return_value=[]):
        with patch("videosplitter.utils.ffmpeg.shutil.which", return_value=None):
            with pytest.raises(FileNotFoundError):
                find_ffmpeg()


def test_get_video_info_parses_probe_output() -> None:
    probe = {
        "streams": [
            {
                "codec_type": "video",
                "codec_name": "h264",
                "width": 1920,
                "height": 1080,
                "avg_frame_rate": "30/1",
                "bit_rate": "5000000",
            },
            {"codec_type": "audio", "codec_name": "aac"},
        ],
        "format": {
            "duration": "120.000000",
            "bit_rate": "5500000",
            "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        },
    }
    mock_proc = subprocess.CompletedProcess(args=[], returncode=0, stdout=json.dumps(probe))
    with patch("videosplitter.utils.ffmpeg.run_ffprobe", return_value=mock_proc):
        info = get_video_info("/tmp/x.mp4")
    assert info.width == 1920
    assert info.height == 1080
    assert info.fps == 30.0
    assert info.codec == "h264"
    assert info.container == "mov"
    assert info.has_audio is True
    assert info.duration.total_seconds() == 120.0


def test_run_ffmpeg_passes_args() -> None:
    fake = MagicMock(return_value=MagicMock(returncode=0, stdout="", stderr=""))
    with patch("videosplitter.utils.ffmpeg.subprocess.run", fake):
        with patch("videosplitter.utils.ffmpeg.find_ffmpeg", return_value=Path("ffmpeg")):
            run_ffmpeg(["-version"])
    args, kwargs = fake.call_args
    assert args[0][0].endswith("ffmpeg") or args[0][0] == "ffmpeg"
    assert "-version" in args[0]
    assert kwargs.get("check") is True


# ---------------------------------------------------------------------------
# logging
# ---------------------------------------------------------------------------


def test_get_logger_returns_named() -> None:
    log = get_logger("videosplitter.test")
    assert log.name == "videosplitter.test"
    assert isinstance(log, logging.Logger)


def test_setup_logging_idempotent(tmp_path) -> None:
    log_file = tmp_path / "log.txt"
    setup_logging(level="DEBUG", log_file=str(log_file))
    setup_logging(level="DEBUG", log_file=str(log_file))
    root = logging.getLogger()
    handlers = [h for h in root.handlers if getattr(h, "_vs_owned", False)]
    assert len(handlers) == 2  # console + file handler
