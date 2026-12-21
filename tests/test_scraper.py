import unittest
from datetime import UTC, datetime

import context  # noqa: F401
import httpx

from src.models import StoryData
from src.rate_limiter import RateLimiter
from src.scraper import RssItemsMaker, story_description_html

DISCUSSION_URL = "https://news.ycombinator.com/item?id=1"
STORY_TIME = 1_700_000_000


def make_story(**fields):
    defaults = {
        "title": "A story",
        "url": "https://www.example.com/a",
        "comments_url": DISCUSSION_URL,
        "order": 0,
        "points": 250,
        "author": "alice",
        "comment_count": 42,
    }
    return StoryData(**{**defaults, **fields})


def fetch_items(comment):
    """Run the scraper against a stand-in API with one story."""
    responses = {
        "/v0/topstories.json": [1],
        "/v0/item/1.json": {
            "type": "story",
            "title": "A story",
            "url": "https://example.com/a",
            "score": 250,
            "by": "alice",
            "time": STORY_TIME,
            "descendants": 42,
            "kids": [2],
        },
        "/v0/item/2.json": comment,
    }
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, json=responses[request.url.path])
    )
    maker = RssItemsMaker(client=httpx.Client(transport=transport))
    maker.rate_limiter = RateLimiter(min_interval_ms=0)
    return maker.fetch_feed_items(max_items=5, min_points=100)


class TestStoryDescription(unittest.TestCase):
    def test_header_shows_domain_without_www_then_points_and_comments(self):
        description = story_description_html(make_story())

        assert (
            '<p><a href="https://www.example.com/a">example.com</a> | 250 points | '
            f'<a href="{DISCUSSION_URL}">42 comments</a> | by alice</p>'
        ) in description

    def test_quote_in_url_cannot_close_the_href(self):
        story = make_story(url='https://example.com/a"onclick="x')

        assert '"onclick=' not in story_description_html(story)

    def test_text_story_starts_with_points_and_shows_its_text(self):
        story = make_story(url=DISCUSSION_URL, description="Body<p>More")

        description = story_description_html(story)

        assert description.startswith("<p>250 points | ")
        assert "<div>Body<p>More</div>" in description

    def test_story_without_comment_has_no_comment_block(self):
        assert "Top comment" not in story_description_html(make_story())


class TestFetchFeedItems(unittest.TestCase):
    def test_item_carries_top_comment_author_and_utc_date(self):
        (item,) = fetch_items({"type": "comment", "by": "bob", "text": "Nice."})

        assert (
            "<p>Top comment, by bob:</p><blockquote>Nice.</blockquote>"
            in item.description
        )
        assert item.author == "alice"
        assert item.comments == DISCUSSION_URL
        # A naive datetime is never equal to an aware one
        assert item.published == datetime.fromtimestamp(STORY_TIME, tz=UTC)

    def test_dead_comment_is_not_shown(self):
        (item,) = fetch_items(
            {"type": "comment", "by": "bob", "text": "Spam.", "dead": True}
        )

        assert "Spam." not in item.description

    def test_deleted_comment_is_not_shown(self):
        (item,) = fetch_items({"type": "comment", "deleted": True})

        assert "Top comment" not in item.description


if __name__ == "__main__":
    unittest.main()
