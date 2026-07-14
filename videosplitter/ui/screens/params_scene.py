"""Scene-mode parameters screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Select, Static

from videosplitter.ui.wizard_state import WizardState

_DETECTORS = [
    ("ContentDetector (hard cuts)", "content"),
    ("ThresholdDetector (fades)", "threshold"),
    ("Wipe/Slide (optical flow)", "wipe_slide"),
    ("Dissolve (bell-curve)", "dissolve"),
    ("TransNetV2 (deep learning)", "transnetv2"),
]


class ParamsSceneScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        cfg = self.state.scene_config
        yield Static("Step 3 of 6 - Scene-mode parameters", id="title")
        with Horizontal(classes="form-row"):
            yield Label("Detector:")
            yield Select(options=_DETECTORS, value=cfg.detector, id="detector")
        with Horizontal(classes="form-row"):
            yield Label("Threshold:")
            yield Input(value=str(cfg.threshold), id="threshold")
        with Horizontal(classes="form-row"):
            yield Label("Min scene length (s):")
            yield Input(value=str(cfg.min_scene_length), id="min-len")
        with Horizontal(id="nav"):
            yield Button("Back", id="back")
            yield Button("Next", id="next", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "back":
            self.action_back()
        elif event.button.id == "next":
            self._save()
            self.action_next()

    def _save(self) -> None:
        det = str(self.query_one("#detector", Select).value)
        thr = float(self.query_one("#threshold", Input).value or "27")
        mlen = float(self.query_one("#min-len", Input).value or "1.5")
        self.state.scene_config = self.state.scene_config.model_copy(
            update={"detector": det, "threshold": thr, "min_scene_length": mlen}
        )

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_next(self) -> None:
        from videosplitter.ui.screens.output_config import OutputConfigScreen
        self.app.push_screen(OutputConfigScreen(self.state))
