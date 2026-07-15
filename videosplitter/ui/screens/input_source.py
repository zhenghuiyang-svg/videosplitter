"""Input source selection (file path or URL)."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static

from videosplitter.ui.i18n import t
from videosplitter.ui.wizard_state import WizardState
from videosplitter.ui.widgets.video_info_panel import VideoInfoPanel
from videosplitter.utils.ffmpeg import get_video_info


class InputSourceScreen(Screen[None]):
    BINDINGS = [
        ("escape", "back", "Back"),
        ("ctrl+r", "load", "Load"),
        ("ctrl+n", "next", "Next"),
    ]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Static(t("input.title"), id="title")
        with Horizontal(classes="form-row"):
            yield Label(t("input.label"))
            yield Input(placeholder=t("input.placeholder"), id="source-input")
        yield Static("", id="source-error", classes="error")
        yield VideoInfoPanel(id="info-panel")
        with Horizontal(id="nav"):
            yield Button(t("common.back"), id="back")
            yield Button(t("input.load"), id="load", variant="primary")
            yield Button(t("common.next"), id="next", variant="success")

    def on_mount(self) -> None:
        if self.state.source_path:
            self.query_one("#source-input", Input).value = self.state.source_path

    def _load(self) -> None:
        src = self.query_one("#source-input", Input).value.strip()
        err = self.query_one("#source-error", Static)
        if not src:
            err.update(t("input.no_source"))
            return
        try:
            if src.startswith("http://") or src.startswith("https://"):
                from videosplitter.io.url_downloader import download

                local = download(src, dest_dir=self.state.output_config.output_dir)
                src = str(local)
            info = get_video_info(src)
        except Exception as exc:
            err.update(t("input.load_failed", error=exc))
            return
        self.state.source_path = src
        self.state.source_info = info
        self.query_one(VideoInfoPanel).update_info(info)
        err.update("")

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        bid = event.button.id
        if bid == "back":
            self.action_back()
        elif bid == "load":
            self._load()
        elif bid == "next":
            if not self.state.source_info:
                self._load()
            if self.state.source_info:
                self.action_next()

    def action_load(self) -> None:
        self._load()

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_next(self) -> None:
        from videosplitter.ui.screens.mode_select import ModeSelectScreen

        self.app.push_screen(ModeSelectScreen(self.state))
