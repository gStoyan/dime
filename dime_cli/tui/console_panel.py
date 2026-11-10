from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import RichLog


class ConsolePanel(Vertical):
    def compose(self) -> ComposeResult:
        yield RichLog(id="status", highlight=False, markup=True, wrap=True)

    def on_mount(self) -> None:
        self._has_output = False

    def _scroll_to_latest(self) -> None:
        status = self.query_one("#status", RichLog)
        self.call_after_refresh(
            status.scroll_end,
            animate=False,
            force=True,
            immediate=True,
            x_axis=False,
            y_axis=True,
        )

    def append_command(self, command: str) -> None:
        if not command:
            return

        status = self.query_one("#status", RichLog)
        if self._has_output:
            status.write("")
        status.write(f"[bold #6fa8dc]$ {command}[/bold #6fa8dc]")
        self._scroll_to_latest()
        self._has_output = True

    def append_output(self, message: str) -> None:
        status = self.query_one("#status", RichLog)
        entry = (message or "").rstrip()
        if not entry:
            return
        for line in entry.splitlines():
            status.write(line)
        self._scroll_to_latest()
        self._has_output = True
