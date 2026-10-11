from __future__ import annotations

from dataclasses import dataclass
from itertools import zip_longest

from rich.table import Table


MAX_TITLE_LENGTH = 100


@dataclass(frozen=True)
class NewsItem:
    title: str
    url: str
    source: str
    published_at: str


def truncate_title(title: str, limit: int = MAX_TITLE_LENGTH) -> str:
    if len(title) <= limit:
        return title
    return f"{title[: limit - 3].rstrip()}..."


def merge_news_items(*groups: list[NewsItem], limit: int) -> list[NewsItem]:
    merged: list[NewsItem] = []

    for row in zip_longest(*groups):
        for item in row:
            if item is None:
                continue
            merged.append(item)
            if len(merged) == limit:
                return merged

    return merged[:limit]


def build_news_table(title: str, items: list[NewsItem]) -> Table:
    table = Table(title=title or None, expand=True)
    table.add_column("#", style="bold")
    table.add_column("Title", ratio=5)
    table.add_column("Source", ratio=1, no_wrap=True, max_width=12)
    table.add_column("Published", ratio=1, no_wrap=True, max_width=16)

    for index, item in enumerate(items, start=1):
        table.add_row(
            str(index),
            f"[link={item.url}]{truncate_title(item.title)}[/link]",
            item.source,
            item.published_at,
        )

    return table