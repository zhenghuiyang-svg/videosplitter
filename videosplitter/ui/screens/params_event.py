"""Event-mode parameters screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Checkbox, Input, Label, Static

from videosplitter.ui.wizard_state import WizardState


class ParamsEventScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        cfg = self.state.event_config
        yield Static("Step 3 of 6 - Event-mode parameters", id="title")
        with Vertical(id="form"):
            with Horizontal(classes="form-row"):
                yield Label("Event types:")
                yield Checkbox("Speech", value="speech" in cfg.event_types, id="et-speech")
                yield Checkbox("Face", value="face" in cfg.event_types, id="et-face")
                yield Checkbox("Text", value="text" in cfg.event_types, id="et-text")
                yield Checkbox("Motion", value="motion" in cfg.event_types, id="et-motion")
            with Horizontal(classes="form-row"):
                yield Label("Min event duration (s):")
                yield Input(value=str(cfg.min_event_duration), id="min-dur")
            with Horizontal(classes="form-row"):
                yield Label("Merge gap (s):")
                yield Input(value=str(cfg.merge_gap), id="merge-gap")
            with Horizontal(classes="form-row"):
                yield Label("Whisper model:")
                yield Input(value=cfg.speech_model, id="whisper")
        with Horizontal(id="nav"):
            yield Button("Back", id="back")
            yield Button("Next", id="next", variant="primary")

    def _save(self) -> None:
        types: list[str] = []
        for k in ("et-speech", "et-face", "et-text", "et-motion"):
            if self.query_one(f"#{k}", Checkbox).value:
                types.append(k.removeprefix("et-"))
        self.state.event_config = self.state.event_config.model_copy(
            update={
                "event_types": tuple(types),
                "min_event_duration": float(self.query_one("#min-dur", Input).value or "1"),
                "merge_gap": float(self.query_one("#merge-gap", Input).value or "0.5"),
                "speech_model": self.query_one("#whisper", Input).value or "base",
            }
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "back":
            self.action_back()
        elif event.button.id == "next":
            self._save()
            self.action_next()

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_next(self) -> None:
        from videosplitter.ui.screens.output_config import OutputConfigScreen
        self.app.push_screen(OutputConfigScreen(self.state))
