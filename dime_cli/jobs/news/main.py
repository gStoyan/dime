from dime_cli.jobs.news.tech import fetch_tech_news, get_tech_news_table, show_tech_news
from dime_cli.jobs.news.world import fetch_world_news, get_world_news_table, show_world_news


def get_news_items(category: str):
    if category == "tech":
        return fetch_tech_news()
    if category == "world":
        return fetch_world_news()
    raise ValueError(f"Unknown news category: {category}")


def get_news_table(category: str):
    if category == "tech":
        return get_tech_news_table()
    if category == "world":
        return get_world_news_table()
    raise ValueError(f"Unknown news category: {category}")

def run(category: str):
    if category == "tech":
        show_tech_news()
    elif category == "world":
        show_world_news()
    else:
        print("Unknown news category.")
        print("Use:")
        print("  dime news tech")
        print("  dime news world")
        print("  dime news business")