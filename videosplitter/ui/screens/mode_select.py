"""Mode selection screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, RadioButton, RadioSet, Static

from videosplitter.models import SplitMode
from videosplitter.ui.wizard_state import WizardState


class ModeSelectScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Static("Step 2 of 6 - Choose a split mode", id="title")
        with Vertical(id="form"):
            with RadioSet(id="mode-set"):
                yield RadioButton("Time - cut every N seconds", id="mode-time", value=True)
                yield RadioButton("Scene - detect scene transitions", id="mode-scene")
                yield RadioButton("Event - detect content events (speech, face, text, motion)", id="mode-event")
                yield RadioButton("Keyframe - split at I-frames (no re-encoding)", id="mode-keyframe")
        with Horizontal(id="nav"):
            yield Button("Back", id="back")
            yield Button("Next", id="next", variant="primary")

    def on_mount(self) -> None:
        rs = self.query_one(RadioSet)
        for button in rs.query(RadioButton):
            if button.id == f"mode-{self.state.mode.value}":
                button.value = True
                break

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "back":
            self.action_back()
        elif event.button.id == "next":
            self.action_next()

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_next(self) -> None:
        rs = self.query_one(RadioSet)
        pressed = rs.pressed_button
        if pressed is None:
            return
        bid = pressed.id or ""
        self.state.mode = {
            "mode-time": SplitMode.TIME,
            "mode-scene": SplitMode.SCENE,
            "mode-event": SplitMode.EVENT,
            "mode-keyframe": SplitMode.KEYFRAME,
        }[bid]
        from videosplitter.ui.screens.params_time import ParamsTimeScreen
        from videosplitter.ui.screens.params_scene import ParamsSceneScreen
        from videosplitter.ui.screens.params_event import ParamsEventScreen
        from videosplitter.ui.screens.params_keyframe import ParamsKeyframeScreen
        target = {
            SplitMode.TIME: ParamsTimeScreen,
            SplitMode.SCENE: ParamsSceneScreen,
            SplitMode.EVENT: ParamsEventScreen,
            SplitMode.KEYFRAME: ParamsKeyframeScreen,
        }[self.state.mode]
        self.app.push_screen(target(self.state))
