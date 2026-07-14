"""Silero VAD: voice activity detection. Splits audio into voiced regions."""

from __future__ import annotations

import subprocess
import tempfile
from datetime import timedelta
from pathlib import Path

from videosplitter.config import EventSplitConfig
from videosplitter.models import SpeechSegment, VideoInfo
from videosplitter.utils.ffmpeg import find_ffmpeg
from videosplitter.utils.logging import get_logger

log = get_logger(__name__)


def _extract_audio_wav(path: str, sample_rate: int = 16000) -> Path:
    """Decode the audio track to 16kHz mono PCM in a temp file. Returns the path."""
    tmp = Path(tempfile.mkstemp(suffix=".wav")[1])
    cmd = [
        str(find_ffmpeg()),
        "-y",
        "-i", path,
        "-ac", "1",
        "-ar", str(sample_rate),
        "-f", "wav",
        "-loglevel", "error",
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)  # noqa: S603
    return tmp


class SileroVAD:
    """Voice activity detection using the Silero ONNX model from torch.hub."""

    def __init__(self, config: EventSplitConfig, info: VideoInfo) -> None:
        self.config = config
        self.info = info
        self._model = None
        self._get_speech_timestamps = None
        self._read_audio = None

    def _load(self) -> None:
        if self._model is not None:
            return
        import torch  # noqa: F401
        model, utils = torch.hub.load(
            repo_or_dir="snakers4/silero-vad",
            model="silero_vad",
            force_reload=False,
            onnx=True,
        )
        self._model = model
        self._get_speech_timestamps = utils[0]
        self._read_audio = utils[1]

    def detect(self, path: str) -> list[SpeechSegment]:
        if not self.info.has_audio:
            return []
        self._load()
        wav_path = _extract_audio_wav(path)
        try:
            audio = self._read_audio(str(wav_path), sampling_rate=16000)
            timestamps = self._get_speech_timestamps(audio, self._model, sampling_rate=16000)
        finally:
            wav_path.unlink(missing_ok=True)
        out: list[SpeechSegment] = []
        for ts in timestamps:
            start = timedelta(seconds=ts["start"] / 16000)
            end = timedelta(seconds=ts["end"] / 16000)
            if (end - start).total_seconds() < self.config.min_event_duration:
                continue
            out.append(SpeechSegment(start=start, end=end, confidence=0.8))
        return out
