from concurrent.futures import ThreadPoolExecutor
import requests

from datetime import datetime
from rich.console import Console

from dime_cli.jobs.news.render import NewsItem, build_news_table, merge_news_items
from dime_cli.jobs.news.rss import fetch_rss_items

HN_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{item_id}.json"
ARS_TECHNICA_RSS_URL = "https://feeds.arstechnica.com/arstechnica/index"


def _fetch_story(session: requests.Session, story_id: int) -> NewsItem:
    story_response = session.get(
        HN_ITEM_URL.format(item_id=story_id),
        timeout=10,
    )
    story_response.raise_for_status()

    story = story_response.json()
    title = story.get("title", "No title")
    url = story.get(
        "url",
        f"https://news.ycombinator.com/item?id={story_id}",
    )
    published_at = datetime.fromtimestamp(story.get("time", 0)).strftime("%Y-%m-%d %H:%M:%S")

    return NewsItem(
        title=title,
        url=url,
        source="Hacker News",
        published_at=published_at,
    )


def _fetch_ars_news(limit: int) -> list[NewsItem]:
    return fetch_rss_items(
        ARS_TECHNICA_RSS_URL,
        "Ars Technica",
        item_tag="./channel/item",
        title_tag="title",
        link_tag="link",
        date_tag="pubDate",
        limit=limit,
    )


def fetch_tech_news(limit: int = 10) -> list[NewsItem]:
    source_limit = max(limit, 5)

    session = requests.Session()
    response = session.get(HN_TOP_STORIES_URL, timeout=10)
    response.raise_for_status()

    story_ids = response.json()[:source_limit]

    with ThreadPoolExecutor(max_workers=min(len(story_ids), 8) or 1) as executor:
        hn_stories = list(executor.map(lambda story_id: _fetch_story(session, story_id), story_ids))

    ars_stories = _fetch_ars_news(source_limit)
    return merge_news_items(hn_stories, ars_stories, limit=limit)


def get_tech_news_table() -> object:
    return build_news_table("Tech News", fetch_tech_news())


def show_tech_news():
    console = Console()
    console.print(get_tech_news_table())
    print()
