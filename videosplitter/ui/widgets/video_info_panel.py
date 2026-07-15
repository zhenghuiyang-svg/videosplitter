"""A read-only widget that displays a VideoInfo."""

from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static

from videosplitter.models import VideoInfo
from videosplitter.ui.i18n import t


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
        yield Static(t("info.title"), id="info-title")
        yield Static("", id="info-body")

    def update_info(self, info: VideoInfo | None) -> None:
        body = self.query_one("#info-body", Static)
        if info is None:
            body.update(Text(t("info.no_video"), style="dim"))
            return
        text = Text()
        text.append(f"{t('info.path')}      {info.path}\n", style="bold")
        text.append(f"{t('info.duration')}  {info.duration}\n")
        text.append(f"{t('info.size')}      {info.width}x{info.height}\n")
        text.append(f"{t('info.fps')}       {info.fps:.2f}\n")
        text.append(f"{t('info.codec')}     {info.codec}\n")
        text.append(f"{t('info.container')} {info.container}\n")
        text.append(f"{t('info.bitrate')}   {info.bitrate // 1000} {t('info.kbps')}\n")
        text.append(f"{t('info.audio')}     {t('info.yes') if info.has_audio else t('info.no')}\n")
        body.update(text)
