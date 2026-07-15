"""Run-and-progress screen. Executes the pipeline and shows progress."""

from __future__ import annotations

from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, ProgressBar, Static

from videosplitter.engines import get_splitter
from videosplitter.io.metadata_writer import write_split_metadata
from videosplitter.io.video_writer import split_segment, write_thumbnail
from videosplitter.ui.i18n import t
from videosplitter.ui.wizard_state import WizardState
from videosplitter.utils.logging import get_logger

log = get_logger(__name__)


class ProgressScreen(Screen[None]):
    BINDINGS = [("q", "quit_app", "Quit")]

    def __init__(self, state: WizardState) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Static(t("progress.title"), id="title")
        with Vertical(id="form"):
            yield Static(t("progress.initializing"), id="status")
            yield ProgressBar(total=100, show_eta=False, id="progress")
        with Horizontal(id="nav"):
            yield Button(t("common.quit"), id="quit", variant="error")

    def on_mount(self) -> None:
        self.run_worker(self._run(), exclusive=True)

    async def _run(self) -> None:
        s = self.state
        status = self.query_one("#status", Static)
        progress = self.query_one("#progress", ProgressBar)
        try:
            if s.source_info is None:
                status.update(t("progress.no_source"))
                return
            status.update(t("progress.detecting"))
            progress.update(progress=5)
            splitter = get_splitter(
                s.mode, s.active_config(), s.source_info, output_config=s.output_config
            )
            meta = splitter.split(s.source_path)
            progress.update(progress=30)
            status.update(t("progress.found_segments", count=len(meta.segments)))
            base = s.base_name()
            ext = Path(s.source_path).suffix or ".mp4"
            out_dir = s.output_config.output_dir
            Path(out_dir).mkdir(parents=True, exist_ok=True)
            for i, seg in enumerate(meta.segments):
                fname = s.output_config.filename_template.format(
                    base=base, index=seg.index, ext=ext
                )
                out_path = str(Path(out_dir) / fname)
                split_segment(s.source_path, seg, out_path, output_config=s.output_config)
                if s.output_config.write_thumbnails and seg.thumbnail_time is not None:
                    thumb_path = str(
                        Path(out_dir)
                        / f"{Path(fname).stem}.{s.output_config.thumbnail_format}"
                    )
                    write_thumbnail(
                        s.source_path,
                        seg.thumbnail_time,
                        thumb_path,
                        output_config=s.output_config,
                    )
                pct = 30 + int((i + 1) / max(1, len(meta.segments)) * 60)
                progress.update(progress=pct)
            if s.output_config.write_metadata:
                write_split_metadata(meta, out_dir, base, output_config=s.output_config)
            progress.update(progress=100)
            status.update(t("progress.done", count=len(meta.segments), dir=out_dir))
        except Exception as exc:
            log.exception("split job failed")
            status.update(t("progress.error", error=exc))
            progress.update(progress=0)

    def on_button_pressed(self, event: Button.Pressed) -> None:  # type: ignore[override]
        if event.button.id == "quit":
            self.app.exit()

    def action_quit_app(self) -> None:
        self.app.exit()
