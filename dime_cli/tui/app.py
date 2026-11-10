from __future__ import annotations

import webbrowser

from rich.console import Group
from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Input, Static

from dime_cli.jobs.news.main import get_news_items
from dime_cli.jobs.news.render import NewsItem, build_news_table
from dime_cli.tui.console_panel import ConsolePanel
from dime_cli.tui.commands import (
    GLOBAL_HELP,
    parse_command,
    run_focus_command,
    run_git_command,
    run_todo_command,
)
from dime_cli.tui.panels import format_focus_panel, format_todo_panel
from dime_cli.tui.styles import DIME_APP_CSS


class DimeTextualApp(App[None]):
    CSS = DIME_APP_CSS

    BINDINGS = [("ctrl+c", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="body"):
            with Vertical(id="left-column"):
                yield Static(id="todo-panel", classes="panel")
            with Vertical(id="right-column"):
                yield Static(id="focus-panel", classes="panel")
                yield Static(id="news-panel", classes="panel")
        yield ConsolePanel(id="console")
        yield Input(placeholder="Try: git, git status, add finish report, start, tech", id="command-bar")
        yield Footer()

    def on_mount(self) -> None:
        self.title = "DIME // TERMINAL"
        self.sub_title = "root@dime:~$"
        self.current_news = "tech"
        self.current_news_items: list[NewsItem] = []
        self.news_cache = "Loading news..."
        self.refresh_panels(fetch_news=True)
        self._console().append_output("Type 'help' for commands.")
        self.set_interval(1, self.refresh_focus_panel)

    def refresh_panels(self, fetch_news: bool = False) -> None:
        self.query_one("#todo-panel", Static).update(self._wrap_panel("TASKS", format_todo_panel()))
        self.refresh_focus_panel()
        if fetch_news:
            try:
                self.current_news_items = get_news_items(self.current_news)
                self.news_cache = self._render_news_group(self.current_news, self.current_news_items)
            except Exception as error:
                self.current_news_items = []
                self.news_cache = self._wrap_panel("NEWS", f"Unable to load {self.current_news} news.\n{error}")
        self.query_one("#news-panel", Static).update(self.news_cache)

    def refresh_focus_panel(self) -> None:
        self.query_one("#focus-panel", Static).update(
            self._wrap_panel("FOCUS", format_focus_panel(compact=True))
        )

    def _wrap_panel(self, title: str, body: str) -> str:
        return f"[b #00ff7f]:: {title} ::[/b #00ff7f]\n{body}"

    def _render_news_group(self, category: str, items: list[NewsItem]):
        hint = Text(f"{category.capitalize()} news. Use 'open <number>' to open an article.", style="dim #33ff33")
        table = build_news_table("", items)
        return Group(hint, table)

    def _open_news_item(self, payload: list[str]) -> str:
        if not payload or not payload[0].isdigit():
            return "Usage: open <number>"

        index = int(payload[0]) - 1
        if index < 0 or index >= len(self.current_news_items):
            return f"Article {payload[0]} is out of range for the current {self.current_news} list."

        article = self.current_news_items[index]
        opened = webbrowser.open(article.url)
        if opened:
            return f"Opened article {payload[0]}: {article.title}"
        return f"Could not open article {payload[0]} automatically. URL: {article.url}"

    def _console(self) -> ConsolePanel:
        return self.query_one("#console", ConsolePanel)

    def _handle_early_command(self, kind: str, payload: list[str], raw: str) -> bool:
        if kind == "noop":
            return True
        if kind == "quit":
            self.exit()
            return True
        if kind == "help":
            self._console().append_output(f"Help\n\n{GLOBAL_HELP.strip()}")
            return True
        if kind == "refresh":
            self.refresh_panels(fetch_news=True)
            self._console().append_output("Panels refreshed.")
            return True
        if kind == "open":
            self._console().append_output(self._open_news_item(payload))
            return True
        if kind == "unknown":
            self._console().append_output(
                f"Unknown command: {raw}\nType 'help' to see available commands."
            )
            return True
        return False

    def _run_feature_command(self, kind: str, payload: list[str]) -> str:
        if kind == "todo":
            message = run_todo_command(payload)
            self.refresh_panels(fetch_news=False)
            return message
        if kind == "focus":
            message = run_focus_command(payload)
            self.refresh_panels(fetch_news=False)
            return message
        if kind == "git":
            return run_git_command(payload)

        category = payload[0] if payload else self.current_news
        self.current_news = category
        self.refresh_panels(fetch_news=True)
        return f"Loaded {category} news."

    def on_input_submitted(self, event: Input.Submitted) -> None:
        raw = event.value.strip()
        event.input.value = ""
        self._console().append_command(raw)
        kind, payload = parse_command(raw)

        if self._handle_early_command(kind, payload, raw):
            return

        try:
            message = self._run_feature_command(kind, payload)
        except Exception as error:
            message = str(error)

        self._console().append_output(message)


def run_textual_app() -> None:
    DimeTextualApp().run()