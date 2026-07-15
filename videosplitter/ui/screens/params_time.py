"""Time-mode parameters screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Button, Checkbox, Input, Label, Static

from videosplitter.ui.i18n import t
from videosplitter.ui.wizard_state import WizardState


class ParamsTimeScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        cfg = self.state.time_config
        yield Static(t("params_time.title"), id="title")
        with Horizontal(classes="form-row"):
            yield Label(t("params_time.segment_duration"))
            yield Input(value=str(cfg.segment_duration), id="seg-dur")
        with Horizontal(classes="form-row"):
            yield Label(t("params_time.min_segment_duration"))
            yield Input(value=str(cfg.min_segment_duration), id="min-seg")
        with Horizontal(classes="form-row"):
            yield Label(t("params_time.align_keyframes"))
            yield Checkbox(value=cfg.align_to_keyframes, id="align-kf")
        with Horizontal(id="nav"):
            yield Button(t("common.back"), id="back")
            yield Button(t("common.next"), id="next", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "back":
            self.action_back()
        elif event.button.id == "next":
            self._save()
            self.action_next()

    def _save(self) -> None:
        seg = float(self.query_one("#seg-dur", Input).value or "60")
        mseg = float(self.query_one("#min-seg", Input).value or "1")
        akf = self.query_one("#align-kf", Checkbox).value
        self.state.time_config = self.state.time_config.model_copy(
            update={"segment_duration": seg, "min_segment_duration": mseg, "align_to_keyframes": akf}
        )

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_next(self) -> None:
        from videosplitter.ui.screens.output_config import OutputConfigScreen

        self.app.push_screen(OutputConfigScreen(self.state))
