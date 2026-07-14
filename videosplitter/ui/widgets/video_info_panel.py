"""A read-only widget that displays a VideoInfo."""

from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static

from videosplitter.models import VideoInfo


class VideoInfoPanel(Vertical):
    """Displays the source video's metadata."""

    DEFAULT_CSS = """
    VideoInfoPanel {
        height: auto;
        padding: 1;
        border: round $secondary;
    }
    """

    def compose(self) -> ComposeResult:
        yield Static("Video Information", id="info-title")
        yield Static("", id="info-body")

    def update_info(self, info: VideoInfo | None) -> None:
        body = self.query_one("#info-body", Static)
        if info is None:
            body.update(Text("No video loaded", style="dim"))
            return
        text = Text()
        text.append(f"Path:      {info.path}\n", style="bold")
        text.append(f"Duration:  {info.duration}\n")
        text.append(f"Size:      {info.width}x{info.height}\n")
        text.append(f"FPS:       {info.fps:.2f}\n")
        text.append(f"Codec:     {info.codec}\n")
        text.append(f"Container: {info.container}\n")
        text.append(f"Bitrate:   {info.bitrate // 1000} kbps\n")
        text.append(f"Audio:     {'yes' if info.has_audio else 'no'}\n")
        body.update(text)
