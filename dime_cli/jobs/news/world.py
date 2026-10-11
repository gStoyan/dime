from rich.console import Console

from dime_cli.jobs.news.render import NewsItem, build_news_table, merge_news_items
from dime_cli.jobs.news.rss import fetch_rss_items

NPR_WORLD_RSS = "https://feeds.npr.org/1004/rss.xml"
BBC_WORLD_RSS = "http://feeds.bbci.co.uk/news/world/rss.xml"


def _fetch_npr_world_news(limit: int) -> list[NewsItem]:
    return fetch_rss_items(
        NPR_WORLD_RSS,
        "NPR World",
        item_tag="./channel/item",
        title_tag="title",
        link_tag="link",
        date_tag="pubDate",
        limit=limit,
    )


def _fetch_bbc_world_news(limit: int) -> list[NewsItem]:
    return fetch_rss_items(
        BBC_WORLD_RSS,
        "BBC World",
        item_tag="./channel/item",
        title_tag="title",
        link_tag="link",
        date_tag="pubDate",
        limit=limit,
    )


def fetch_world_news(limit: int = 10) -> list[NewsItem]:
    source_limit = max(limit, 5)
    bbc_items = _fetch_bbc_world_news(source_limit)
    npr_items = _fetch_npr_world_news(source_limit)
    return merge_news_items(bbc_items, npr_items, limit=limit)


def get_world_news_table() -> object:
    return build_news_table("World News", fetch_world_news())


def show_world_news():
    console = Console()
    console.print(get_world_news_table())
    print()