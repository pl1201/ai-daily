from datetime import UTC, datetime

from crawler.models import Item
from crawler.pipeline.dedupe import dedupe
from crawler.pipeline.rank import rank
from crawler.util import make_id, normalize_url, short_summary

T = datetime(2026, 12, 1, tzinfo=UTC)


def item(url, source="hackernews", category="dev_news", **metrics):
    return Item(
        id=make_id(url),
        title=f"t {url}",
        url=url,
        source=source,
        category=category,
        published_at=T,
        metrics=metrics,
    )


def test_normalize_url_strips_tracking_and_noise():
    assert (
        normalize_url("HTTPS://www.Example.com/a/?utm_source=x&id=1#frag")
        == "https://example.com/a?id=1"
    )
    assert make_id("https://example.com/a/") == make_id("https://www.example.com/a?utm_medium=z")


def test_hn_post_pointing_to_github_repo_merges_into_github_item():
    hn = item("https://github.com/o/r", source="hackernews", points=300, comments=40)
    gh = item("https://www.github.com/o/r/", source="github", category="repo", stars=900)
    gh.tags = ["llm"]
    out = dedupe([hn, gh])
    assert len(out) == 1
    assert out[0].source == "github"
    assert out[0].also_on == ["hackernews"]
    assert out[0].metrics["hackernews_points"] == 300 and out[0].metrics["stars"] == 900


def test_dedupe_keeps_distinct_urls():
    assert len(dedupe([item("https://a.test/1"), item("https://a.test/2")])) == 2


def test_rank_scores_are_normalized_and_sorted():
    items = [
        item("https://a.test/1", points=10),
        item("https://a.test/2", points=1000),
        item("https://a.test/3", points=100),
    ]
    sections = rank(items, 15)
    assert [i.metrics["points"] for i in sections.dev_news] == [1000, 100, 10]
    assert sections.dev_news[0].score == 100.0
    assert 0 < sections.dev_news[-1].score < sections.dev_news[0].score


def test_rank_hand_computed_example():
    # 100 * ln(1+100) / ln(1+1000) = 100 * 4.6151 / 6.9088 = 66.8
    items = [item("https://a.test/1", points=1000), item("https://a.test/2", points=100)]
    assert rank(items, 15).dev_news[1].score == 66.8


def test_rank_limits_items_per_section_and_routes_by_category():
    items = [item(f"https://a.test/{i}", points=i + 1) for i in range(20)]
    items.append(item("https://github.com/o/r", source="github", category="repo", stars=5))
    sections = rank(items, 15)
    assert len(sections.dev_news) == 15 and len(sections.repos) == 1


def test_short_summary_limits_sentences_and_strips_html():
    text = "<p>Một câu. Hai câu! Ba câu.</p>"
    assert short_summary(text) == "Một câu. Hai câu!"
    assert short_summary(None) == ""
    assert len(short_summary("x" * 1000)) <= 300
