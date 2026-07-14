"""Welcome screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Button, Static

from videosplitter.ui.wizard_state import WizardState


class WelcomeScreen(Screen[None]):
    BINDINGS = [("enter", "next", "Start"), ("q", "quit_app", "Quit")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Static("VideoSplitter", id="title")
        yield Static("Intelligent video splitting for time, scene, event, and keyframe modes.", id="subtitle")
        yield Static("Press Enter to begin, q to quit.", classes="muted")
        yield Static("", id="spacer")
        yield Button("Start", id="start", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "start":
            self.action_next()

    def action_next(self) -> None:
        from videosplitter.ui.screens.input_source import InputSourceScreen
        self.app.push_screen(InputSourceScreen(self.state))

    def action_quit_app(self) -> None:
        self.app.exit()
