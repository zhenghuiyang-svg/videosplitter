"""Welcome screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Button, Static

from videosplitter.ui.i18n import t
from videosplitter.ui.wizard_state import WizardState


class WelcomeScreen(Screen[None]):
    BINDINGS = [("enter", "next", "Start"), ("q", "quit_app", "Quit")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Static(t("welcome.title"), id="title")
        yield Static(t("welcome.subtitle"), id="subtitle")
        yield Static(t("welcome.hint"), classes="muted")
        yield Static("", id="spacer")
        yield Button(t("welcome.start"), id="start", variant="primary")
        yield Button(t("welcome.lang"), id="toggle-lang", variant="default")

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "start":
            self.action_next()
        elif event.button.id == "toggle-lang":
            from videosplitter.ui.i18n import toggle_lang

            toggle_lang()

    def action_next(self) -> None:
        from videosplitter.ui.screens.input_source import InputSourceScreen

        self.app.push_screen(InputSourceScreen(self.state))

    def action_quit_app(self) -> None:
        self.app.exit()
