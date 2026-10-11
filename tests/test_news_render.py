import unittest

from dime_cli.jobs.news.render import NewsItem, build_news_table, merge_news_items, truncate_title


class NewsRenderTests(unittest.TestCase):
    def test_build_news_table_uses_consistent_columns(self):
        table = build_news_table(
            "News",
            [
                NewsItem(
                    title="Story",
                    url="https://example.com/story",
                    source="Example",
                    published_at="2026-10-11 10:00:00",
                )
            ],
        )

        self.assertEqual([column.header for column in table.columns], ["#", "Title", "Source", "Published"])
        self.assertEqual(table.columns[1]._cells[0], "[link=https://example.com/story]Story[/link]")

    def test_build_news_table_preserves_multiple_sources(self):
        table = build_news_table(
            "News",
            [
                NewsItem("Story 1", "https://example.com/1", "Hacker News", "2026-10-11 10:00"),
                NewsItem("Story 2", "https://example.com/2", "The Verge", "2026-10-11 10:05"),
            ],
        )

        self.assertEqual(table.columns[2]._cells, ["Hacker News", "The Verge"])

    def test_merge_news_items_interleaves_sources(self):
        merged = merge_news_items(
            [
                NewsItem("A1", "https://example.com/a1", "A", "1"),
                NewsItem("A2", "https://example.com/a2", "A", "2"),
            ],
            [
                NewsItem("B1", "https://example.com/b1", "B", "1"),
                NewsItem("B2", "https://example.com/b2", "B", "2"),
            ],
            limit=4,
        )

        self.assertEqual([item.source for item in merged], ["A", "B", "A", "B"])

    def test_build_news_table_allows_compact_titleless_rendering(self):
        table = build_news_table(
            "",
            [NewsItem("Story", "https://example.com/story", "Example", "2026-10-11 10:00")],
        )

        self.assertIsNone(table.title)

    def test_truncate_title_adds_ellipsis_for_long_titles(self):
        title = "This is a very long headline that should be truncated before it takes too much space"

        truncated = truncate_title(title, limit=20)

        self.assertEqual(truncated, "This is a very lo...")

    def test_truncate_title_uses_default_limit(self):
        title = "A" * 90

        truncated = truncate_title(title)

        self.assertEqual(len(truncated), 80)
        self.assertTrue(truncated.endswith("..."))


if __name__ == "__main__":
    unittest.main()