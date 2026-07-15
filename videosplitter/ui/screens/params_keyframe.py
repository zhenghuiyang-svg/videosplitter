"""Keyframe-mode parameters screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Button, Checkbox, Input, Label, Static

from videosplitter.ui.i18n import t
from videosplitter.ui.wizard_state import WizardState


class ParamsKeyframeScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        cfg = self.state.keyframe_config
        yield Static(t("params_keyframe.title"), id="title")
        with Horizontal(classes="form-row"):
            yield Label(t("params_keyframe.min_gap"))
            yield Input(value=str(cfg.min_gap), id="min-gap")
        with Horizontal(classes="form-row"):
            yield Label(t("params_keyframe.max_keyframes"))
            yield Input(value=str(cfg.max_keyframes), id="max-kf")
        with Horizontal(classes="form-row"):
            yield Label(t("params_keyframe.scene_change_only"))
            yield Checkbox(value=cfg.scene_change_only, id="scene-only")
        with Horizontal(id="nav"):
            yield Button(t("common.back"), id="back")
            yield Button(t("common.next"), id="next", variant="primary")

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
