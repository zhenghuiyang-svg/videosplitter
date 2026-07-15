"""Output configuration screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Button, Checkbox, Input, Label, Static

from videosplitter.ui.i18n import t
from videosplitter.ui.wizard_state import WizardState


class OutputConfigScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        cfg = self.state.output_config
        yield Static(t("output.title"), id="title")
        with Horizontal(classes="form-row"):
            yield Label(t("output.output_dir"))
            yield Input(value=cfg.output_dir, id="out-dir")
        with Horizontal(classes="form-row"):
            yield Label(t("output.filename_template"))
            yield Input(value=cfg.filename_template, id="fname-tpl")
        with Horizontal(classes="form-row"):
            yield Label(t("output.overwrite"))
            yield Checkbox(value=cfg.overwrite, id="overwrite")
        with Horizontal(classes="form-row"):
            yield Label(t("output.write_metadata"))
            yield Checkbox(value=cfg.write_metadata, id="write-meta")
        with Horizontal(classes="form-row"):
            yield Label(t("output.write_thumbnails"))
            yield Checkbox(value=cfg.write_thumbnails, id="write-thumb")
        with Horizontal(id="nav"):
            yield Button(t("common.back"), id="back")
            yield Button(t("common.next"), id="next", variant="primary")

    def _save(self) -> None:
        self.state.output_config = self.state.output_config.model_copy(
            update={
                "output_dir": self.query_one("#out-dir", Input).value or "./output",
                "filename_template": self.query_one("#fname-tpl", Input).value or "{base}_{index:04d}{ext}",
                "overwrite": self.query_one("#overwrite", Checkbox).value,
                "write_metadata": self.query_one("#write-meta", Checkbox).value,
                "write_thumbnails": self.query_one("#write-thumb", Checkbox).value,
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
        from videosplitter.ui.screens.review import ReviewScreen

        self.app.push_screen(ReviewScreen(self.state))
