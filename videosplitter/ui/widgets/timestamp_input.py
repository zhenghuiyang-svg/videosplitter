"""A Textual Input that accepts HH:MM:SS.mmm timecodes."""

from __future__ import annotations

from datetime import timedelta

from textual.widgets import Input

from videosplitter.utils.timecode import seconds_to_timecode, timecode_to_seconds


class TimestampInput(Input):
    """Input field that validates a timecode on submit."""

    DEFAULT_CSS = """
    TimestampInput {
        width: 1fr;
    }
    """

    def __init__(self, value: timedelta = timedelta(0), **kwargs: object) -> None:
        super().__init__(value=seconds_to_timecode(value.total_seconds()), **kwargs)
        self._td: timedelta = value

    @property
    def timedelta(self) -> timedelta:
        return self._td

    async def on_input_submitted(self, event: Input.Submitted) -> None:  # type: ignore[name-defined]
        try:
            self._td = timedelta(seconds=timecode_to_seconds(self.value))
            self.remove_class("error")
        except ValueError:
            self.add_class("error")
