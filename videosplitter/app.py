"""Textual App entry point for VideoSplitter."""

from __future__ import annotations

import sys
from importlib.resources import files

from textual.app import App
from textual.binding import Binding

from videosplitter import __version__
from videosplitter.ui.i18n import on_lang_change, off_lang_change, toggle_lang
from videosplitter.ui.screens.welcome import WelcomeScreen
from videosplitter.ui.wizard_state import WizardState

# Use importlib.resources so the path works both in development and when
# frozen by PyInstaller (where __file__ points to _internal/app.py, not
# the original package directory).
_CSS_PATH = str(files("videosplitter.ui") / "styles.tcss")


class VideoSplitterApp(App[None]):
    """The top-level TUI application."""

    TITLE = "VideoSplitter"
    SUB_TITLE = f"v{__version__}"
    CSS_PATH = _CSS_PATH

    BINDINGS = [
        Binding("ctrl+c", "quit_app", "Quit", show=True),
        Binding("q", "quit_app", "Quit"),
        Binding("ctrl+l", "toggle_language", "Language", show=True),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.state = WizardState()

    def on_mount(self) -> None:
        on_lang_change(self._on_lang_changed)
        self.push_screen(WelcomeScreen(self.state))

    def on_unmount(self) -> None:
        off_lang_change(self._on_lang_changed)

    def action_quit_app(self) -> None:
        self.exit()

    def action_toggle_language(self) -> None:
        toggle_lang()

    def _on_lang_changed(self) -> None:
        """Recompose the active screen so all t() calls pick up the new language."""
        screen = self.screen
        # Persist any unsaved form state before recomposing
        if hasattr(screen, "_save"):
            screen._save()  # noqa: SLF001
        screen.recompose()


def main() -> int:
    """Console entry point. Returns a process exit code."""
    app = VideoSplitterApp()
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
