"""Keyframe-mode parameters screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Button, Checkbox, Input, Label, Static

from videosplitter.ui.wizard_state import WizardState


class ParamsKeyframeScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        cfg = self.state.keyframe_config
        yield Static("Step 3 of 6 - Keyframe-mode parameters", id="title")
        with Horizontal(classes="form-row"):
            yield Label("Min gap between keyframes (s):")
            yield Input(value=str(cfg.min_gap), id="min-gap")
        with Horizontal(classes="form-row"):
            yield Label("Max keyframes:")
            yield Input(value=str(cfg.max_keyframes), id="max-kf")
        with Horizontal(classes="form-row"):
            yield Label("Scene change only:")
            yield Checkbox(value=cfg.scene_change_only, id="scene-only")
        with Horizontal(id="nav"):
            yield Button("Back", id="back")
            yield Button("Next", id="next", variant="primary")

    def _save(self) -> None:
        self.state.keyframe_config = self.state.keyframe_config.model_copy(
            update={
                "min_gap": float(self.query_one("#min-gap", Input).value or "2"),
                "max_keyframes": int(self.query_one("#max-kf", Input).value or "10000"),
                "scene_change_only": self.query_one("#scene-only", Checkbox).value,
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
