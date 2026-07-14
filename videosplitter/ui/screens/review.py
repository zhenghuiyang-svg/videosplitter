"""Review-and-confirm screen."""

from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Button, Static

from videosplitter.ui.wizard_state import WizardState


class ReviewScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Static("Step 5 of 6 - Review", id="title")
        yield Static(self._summary(), id="summary")
        with Horizontal(id="nav"):
            yield Button("Back", id="back")
            yield Button("Run", id="run", variant="success")

    def _summary(self) -> Text:
        s = self.state
        t = Text()
        t.append("Source\n", style="bold")
        if s.source_info is not None:
            t.append(f"  {s.source_info.path}\n")
            t.append(f"  duration={s.source_info.duration}, {s.source_info.width}x{s.source_info.height}\n")
        else:
            t.append("  (none)\n", style="dim")
        t.append("\nMode\n", style="bold")
        t.append(f"  {s.mode.value}\n")
        t.append("\nActive config\n", style="bold")
        t.append(f"  {s.active_config().model_dump()}\n")
        t.append("\nOutput\n", style="bold")
        t.append(f"  {s.output_config.model_dump()}\n")
        return t

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "back":
            self.action_back()
        elif event.button.id == "run":
            self.action_next()

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_next(self) -> None:
        from videosplitter.ui.screens.progress import ProgressScreen
        self.app.push_screen(ProgressScreen(self.state))
