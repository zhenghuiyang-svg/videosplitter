"""Speech detection and transcription using faster-whisper."""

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


def _extract_audio(path: str) -> Path:
    tmp = Path(tempfile.mkstemp(suffix=".wav")[1])
    cmd = [
        str(find_ffmpeg()),
        "-y",
        "-i", path,
        "-ac", "1",
        "-ar", "16000",
        "-f", "wav",
        "-loglevel", "error",
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)  # noqa: S603
    return tmp


class WhisperDetector:
    """faster-whisper transcription. Output is SpeechSegment with text and language."""

    VALID_SIZES = ("tiny", "base", "small", "medium", "large-v2", "large-v3")

    def __init__(self, config: EventSplitConfig, info: VideoInfo) -> None:
        self.config = config
        self.info = info
        self.model_size = (
            config.speech_model if config.speech_model in self.VALID_SIZES else "base"
        )
        self._model = None

    def _load(self) -> None:
        if self._model is not None:
            return
        from faster_whisper import WhisperModel
        device = self.config.speech_device
        if device == "auto":
            device = "cuda" if self._cuda_available() else "cpu"
        log.info("loading faster-whisper model %s on %s", self.model_size, device)
        self._model = WhisperModel(self.model_size, device=device, compute_type="int8")

    @staticmethod
    def _cuda_available() -> bool:
        try:
            import torch
            return bool(torch.cuda.is_available())
        except Exception:
            return False

    def detect(self, path: str) -> list[SpeechSegment]:
        if not self.info.has_audio:
            return []
        self._load()
        assert self._model is not None
        wav = _extract_audio(path)
        try:
            language = None if self.config.language == "auto" else self.config.language
            segments_iter, info_obj = self._model.transcribe(
                str(wav), language=language, vad_filter=True
            )
            out: list[SpeechSegment] = []
            for s in segments_iter:
                start = timedelta(seconds=s.start)
                end = timedelta(seconds=s.end)
                if (end - start).total_seconds() < self.config.min_event_duration:
                    continue
                out.append(
                    SpeechSegment(
                        start=start,
                        end=end,
                        text=s.text.strip(),
                        language=info_obj.language or "auto",
                        confidence=getattr(s, "avg_logprob", 0.0) or 0.0,
                    )
                )
            return out
        finally:
            wav.unlink(missing_ok=True)
