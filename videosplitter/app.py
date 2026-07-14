"""Textual App entry point for VideoSplitter."""

from __future__ import annotations

import sys

from textual.app import App
from textual.binding import Binding

from videosplitter import __version__
from videosplitter.ui.screens.welcome import WelcomeScreen
from videosplitter.ui.wizard_state import WizardState


class VideoSplitterApp(App[None]):
    """The top-level TUI application."""

    TITLE = "VideoSplitter"
    SUB_TITLE = f"v{__version__}"
    CSS_PATH = "ui/styles.tcss"

    BINDINGS = [
        Binding("ctrl+c", "quit_app", "Quit", show=True),
        Binding("q", "quit_app", "Quit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.state = WizardState()

    def on_mount(self) -> None:
        self.push_screen(WelcomeScreen(self.state))

    def action_quit_app(self) -> None:
        self.exit()


def main() -> int:
    """Console entry point. Returns a process exit code."""
    app = VideoSplitterApp()
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
