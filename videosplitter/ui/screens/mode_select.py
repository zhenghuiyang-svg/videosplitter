"""Mode selection screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, RadioButton, RadioSet, Static

from videosplitter.models import SplitMode
from videosplitter.ui.i18n import t
from videosplitter.ui.wizard_state import WizardState


class ModeSelectScreen(Screen[None]):
    BINDINGS = [("escape", "back", "Back"), ("ctrl+n", "next", "Next")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Static(t("mode.title"), id="title")
        with Vertical(id="form"):
            with RadioSet(id="mode-set"):
                yield RadioButton(t("mode.time"), id="mode-time", value=True)
                yield RadioButton(t("mode.scene"), id="mode-scene")
                yield RadioButton(t("mode.event"), id="mode-event")
                yield RadioButton(t("mode.keyframe"), id="mode-keyframe")
        with Horizontal(id="nav"):
            yield Button(t("common.back"), id="back")
            yield Button(t("common.next"), id="next", variant="primary")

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
