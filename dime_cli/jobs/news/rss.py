from __future__ import annotations

import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

import requests

from dime_cli.jobs.news.render import NewsItem


DEFAULT_HEADERS = {
    "User-Agent": "dime-cli/0.1 (+https://github.com/)"
}


def _format_datetime(raw_value: str | None) -> str:
    if not raw_value:
        return "Unknown"

    try:
        return parsedate_to_datetime(raw_value).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, IndexError):
        pass

    if "T" in raw_value:
        return raw_value.replace("T", " ")[:16]

    return raw_value[:16]


def fetch_rss_items(
    url: str,
    source_name: str,
    *,
    item_tag: str,
    title_tag: str,
    link_tag: str,
    date_tag: str,
    limit: int,
    namespace: dict[str, str] | None = None,
    is_atom_link: bool = False,
) -> list[NewsItem]:
    try:
        response = requests.get(url, headers=DEFAULT_HEADERS, timeout=10)
        response.raise_for_status()
        root = ET.fromstring(response.content)
    except (requests.RequestException, ET.ParseError):
        return []

    entries = root.findall(item_tag, namespace or {})[:limit]

    items: list[NewsItem] = []
    for entry in entries:
        title = entry.find(title_tag, namespace or {})
        link = entry.find(link_tag, namespace or {})
        published = entry.find(date_tag, namespace or {})

        title_text = title.text.strip() if title is not None and title.text else "No title"
        if is_atom_link:
            link_url = link.get("href") if link is not None else ""
        else:
            link_url = link.text.strip() if link is not None and link.text else ""
        published_at = _format_datetime(published.text.strip() if published is not None and published.text else None)

        items.append(
            NewsItem(
                title=title_text,
                url=link_url or url,
                source=source_name,
                published_at=published_at,
            )
        )

    return items