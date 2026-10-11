from __future__ import annotations

import webbrowser

from rich.console import Group
from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Input, Static

from dime_cli.jobs.news.main import get_news_items
from dime_cli.jobs.news.render import NewsItem, build_news_table
from dime_cli.tui.commands import GLOBAL_HELP, parse_command, run_focus_command, run_todo_command
from dime_cli.tui.panels import format_focus_panel, format_todo_panel


class DimeTextualApp(App[None]):
    CSS = """
    Screen {
        layout: vertical;
    }

    #body {
        height: 1fr;
        padding: 1 2;
    }

    .panel {
        border: round $accent;
        padding: 0 1;
        width: 1fr;
        height: 1fr;
        overflow: hidden hidden;
    }

    #left-column,
    #right-column {
        width: 1fr;
        height: 1fr;
    }

    #focus-panel {
        height: 1fr;
    }

    #news-panel {
        height: 1.2fr;
    }

    #command-bar {
        dock: bottom;
        height: 3;
        margin: 0 2 1 2;
    }

    #status {
        dock: bottom;
        height: 13;
        margin: 0 2 1 2;
        border: round $secondary;
        background: $surface-darken-1;
        color: $text;
        padding: 0 1;
        overflow-y: auto;
    }
    """

    BINDINGS = [("ctrl+c", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="body"):
            with Vertical(id="left-column"):
                yield Static(id="todo-panel", classes="panel")
            with Vertical(id="right-column"):
                yield Static(id="focus-panel", classes="panel")
                yield Static(id="news-panel", classes="panel")
        yield Static("Type 'help' for commands.", id="status")
        yield Input(placeholder="Try: add finish report, start, tech, refresh", id="command-bar")
        yield Footer()

    def on_mount(self) -> None:
        self.current_news = "tech"
        self.current_news_items: list[NewsItem] = []
        self.news_cache = "Loading news..."
        self.refresh_panels(fetch_news=True)
        self.set_interval(1, self.refresh_focus_panel)

    def refresh_panels(self, fetch_news: bool = False) -> None:
        self.query_one("#todo-panel", Static).update(self._wrap_panel("Todo", format_todo_panel()))
        self.refresh_focus_panel()
        if fetch_news:
            try:
                self.current_news_items = get_news_items(self.current_news)
                self.news_cache = self._render_news_group(self.current_news, self.current_news_items)
            except Exception as error:
                self.current_news_items = []
                self.news_cache = self._wrap_panel("News", f"Unable to load {self.current_news} news.\n{error}")
        self.query_one("#news-panel", Static).update(self.news_cache)

    def refresh_focus_panel(self) -> None:
        self.query_one("#focus-panel", Static).update(self._wrap_panel("Focus", format_focus_panel()))

    def _wrap_panel(self, title: str, body: str) -> str:
        return f"[b]{title}[/b]\n\n{body}"

    def _render_news_group(self, category: str, items: list[NewsItem]):
        hint = Text(f"{category.capitalize()} news. Use 'open <number>' to open an article.", style="dim")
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

    def _set_status(self, message: str) -> None:
        self.query_one("#status", Static).update(message)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        raw = event.value.strip()
        event.input.value = ""
        kind, payload = parse_command(raw)

        if kind == "noop":
            return
        if kind == "quit":
            self.exit()
            return
        if kind == "help":
            self._set_status(f"[b]Help[/b]\n\n{GLOBAL_HELP.strip()}")
            return
        if kind == "refresh":
            self.refresh_panels(fetch_news=True)
            self._set_status("Panels refreshed.")
            return
        if kind == "open":
            self._set_status(self._open_news_item(payload))
            return
        if kind == "unknown":
            self._set_status(f"Unknown command: {raw}\nType 'help' to see available commands.")
            return

        try:
            if kind == "todo":
                message = run_todo_command(payload)
                self.refresh_panels(fetch_news=False)
            elif kind == "focus":
                message = run_focus_command(payload)
                self.refresh_panels(fetch_news=False)
            else:
                category = payload[0] if payload else self.current_news
                self.current_news = category
                self.refresh_panels(fetch_news=True)
                message = f"Loaded {category} news."
        except Exception as error:
            message = str(error)

        self._set_status(message)


def run_textual_app() -> None:
    DimeTextualApp().run()