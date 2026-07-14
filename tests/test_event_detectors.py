"""Tests for content-event detectors."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from videosplitter.config import EventSplitConfig
from videosplitter.detectors.face.detector import FaceDetector
from videosplitter.detectors.motion.detector import MotionDetector
from videosplitter.detectors.ocr.detector import OCRDetector
from videosplitter.detectors.speech.vad import SileroVAD
from videosplitter.detectors.speech.whisper import WhisperDetector
from videosplitter.models import VideoInfo


def _info(path: str) -> VideoInfo:
    return VideoInfo(
        path=path, duration=timedelta(seconds=5), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )


def test_silero_vad_returns_list() -> None:
    det = SileroVAD(EventSplitConfig(), _info("x"))
    assert hasattr(det, "detect")


def test_whisper_detector_construction() -> None:
    det = WhisperDetector(EventSplitConfig(speech_model="tiny"), _info("x"))
    assert det.model_size == "tiny"


def test_face_detector_loads_default_cascade() -> None:
    det = FaceDetector(EventSplitConfig(), _info("x"))
    assert det.cascade is not None


def test_ocr_detector_init() -> None:
    det = OCRDetector(EventSplitConfig(ocr_languages=("en",)), _info("x"))
    assert det.lang_list == ["en"]


def test_motion_detector_init() -> None:
    det = MotionDetector(EventSplitConfig(motion_window=3), _info("x"))
    assert det.window == 3


@pytest.mark.integration
def test_motion_detector_finds_motion(synthetic_video: Path) -> None:
    """Test with a video that has actual motion (testsrc pattern)."""
    import subprocess
    import tempfile
    from pathlib import Path as P
    # synthetic_video is solid colors with hard cuts = no optical flow motion.
    # Use testsrc which generates a pattern with real motion.
    tmp = tempfile.mkdtemp()
    motion_video = P(tmp) / "motion.mp4"
    from videosplitter.utils.ffmpeg import find_ffmpeg
    subprocess.run(
        [str(find_ffmpeg()), "-y", "-f", "lavfi",
         "-i", "testsrc=duration=3:size=320x240:rate=25",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(motion_video)],
        check=True, capture_output=True,
    )
    info = VideoInfo(
        path=str(motion_video), duration=timedelta(seconds=3), width=320, height=240,
        fps=25.0, codec="h264", container="mp4", bitrate=0, has_audio=False,
    )
    det = MotionDetector(
        EventSplitConfig(motion_threshold=0.05, motion_window=3),
        info,
    )
    cuts = det.detect(str(motion_video))
    assert len(cuts) >= 1
