from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import RichLog


class ConsolePanel(Vertical):
    def compose(self) -> ComposeResult:
        yield RichLog(id="status", highlight=False, markup=True, wrap=True)

    def on_mount(self) -> None:
        self._entries: list[str] = []
        self._loading_line: str | None = None

    def _render_entries(self) -> None:
        status = self.query_one("#status", RichLog)
        status.clear()
        for line in self._entries:
            status.write(line)
        if self._loading_line is not None:
            if self._entries:
                status.write("")
            status.write(self._loading_line)
        self._scroll_to_latest()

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

        if self._entries:
            self._entries.append("")
        self._entries.append(f"[bold #6fa8dc]$ {command}[/bold #6fa8dc]")
        self._render_entries()

    def append_output(self, message: str) -> None:
        entry = (message or "").rstrip()
        if not entry:
            return

        self._entries.extend(entry.splitlines())
        self._render_entries()

    def show_loading(self, message: str) -> None:
        self._loading_line = message
        self._render_entries()

    def clear_loading(self) -> None:
        if self._loading_line is None:
            return
        self._loading_line = None
        self._render_entries()
