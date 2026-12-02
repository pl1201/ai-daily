import httpx
import pytest

from crawler import http
from crawler.adapters.arxiv import Arxiv, abs_url
from crawler.adapters.devto import DevTo
from crawler.adapters.github import GitHubRepos, suspicion
from crawler.adapters.hackernews import HackerNews
from crawler.adapters.hf_papers import HfPapers
from crawler.adapters.lobsters import Lobsters
from crawler.adapters.rss import RssFeed
from tests.conftest import NOW, fixture_json, make_mock_client, routing_handler
from tests.routing import make_handler

# ---------------------------------------------------------------- Hacker News


def test_hackernews_parses_fixture(config):
    items = HackerNews(config["sources"]["hackernews"]).fetch(
        make_mock_client(routing_handler()), NOW
    )
    raw = fixture_json("hn_algolia.json")["hits"]
    assert 0 < len(items) <= len(raw)
    first = items[0]
    assert first.source == "hackernews" and first.category == "dev_news"
    assert first.metrics["points"] == raw[0]["points"]
    assert first.url.startswith("http") and len(first.id) == 12


def test_hackernews_sends_time_and_points_filter(config):
    seen = {}

    def handler(request):
        seen.update(request.url.params)
        return httpx.Response(200, json={"hits": []})

    HackerNews(config["sources"]["hackernews"]).fetch(make_mock_client(handler), NOW)
    assert seen["tags"] == "story"
    assert f"created_at_i>{int(NOW.timestamp()) - 86400}" in seen["numericFilters"]
    assert "points>=50" in seen["numericFilters"]


def test_hackernews_ask_hn_falls_back_to_discussion_url(config):
    payload = {
        "hits": [
            {
                "objectID": "42",
                "title": "Ask HN: x",
                "url": None,
                "points": 90,
                "num_comments": 3,
                "created_at": "2026-12-01T10:00:00.000Z",
            }
        ]
    }
    client = make_mock_client(lambda r: httpx.Response(200, json=payload))
    (item,) = HackerNews(config["sources"]["hackernews"]).fetch(client, NOW)
    assert item.url == "https://news.ycombinator.com/item?id=42"


def test_hackernews_bad_payload_raises(config):
    client = make_mock_client(lambda r: httpx.Response(200, json={"unexpected": 1}))
    with pytest.raises(http.FetchError):
        HackerNews(config["sources"]["hackernews"]).fetch(client, NOW)


# --------------------------------------------------------------------- GitHub


def test_github_filters_spam_and_merges_topics(config, no_sleep):
    adapter = GitHubRepos(config["sources"]["github"], sleep=no_sleep)
    items = adapter.fetch(make_mock_client(routing_handler()), NOW)
    names = {i.title for i in items}
    # fixture thật: 1 repo có thật + 2 repo "…-windows/…-webui" nhiều sao, ít mã, mô tả lặp
    assert names == {"alesha-pro/llm.asm"}
    assert all(i.category == "repo" and "stars" in i.metrics for i in items)
    assert len(no_sleep) == len(config["sources"]["github"]["topics"]) - 1


def test_github_spam_threshold_zero_keeps_everything(config, no_sleep):
    cfg = {**config["sources"]["github"], "spam_threshold": 99}
    items = GitHubRepos(cfg, sleep=no_sleep).fetch(make_mock_client(routing_handler()), NOW)
    assert len(items) == len(fixture_json("github_search.json")["items"])


def test_suspicion_scores_real_fixture_repos():
    repos = {r["full_name"]: r for r in fixture_json("github_search.json")["items"]}
    real = suspicion(repos["alesha-pro/llm.asm"])
    fake = suspicion(repos["mays69426/oobabooga-webui"])
    assert real[0] == 0
    assert fake[0] >= 3 and fake[1]


def test_suspicion_single_signal_is_not_enough():
    legit_small_list = {
        "name": "awesome-x",
        "description": "A curated list of resources about inference",
        "stargazers_count": 400,
        "forks_count": 60,
        "open_issues_count": 0,
        "size": 20,
    }
    assert suspicion(legit_small_list)[0] == 1  # chỉ "ít mã"; ngưỡng mặc định 2 nên được giữ


def test_github_query_has_created_topic_and_stars(config, no_sleep):
    queries = []

    def handler(request):
        queries.append(request.url.params["q"])
        return httpx.Response(200, json={"items": []})

    GitHubRepos(config["sources"]["github"], sleep=no_sleep).fetch(make_mock_client(handler), NOW)
    assert queries[0] == "topic:llm created:>=2026-11-24 stars:>=20"
    assert len(queries) == len(config["sources"]["github"]["topics"])


def test_github_survives_one_topic_failing(config, no_sleep):
    calls = iter(range(100))

    def handler(request):
        if next(calls) == 0:
            return httpx.Response(422)  # 4xx không retry
        return httpx.Response(200, json=fixture_json("github_search.json"))

    items = GitHubRepos(config["sources"]["github"], sleep=no_sleep).fetch(
        make_mock_client(handler), NOW
    )
    assert items


def test_github_all_topics_failing_raises(config, no_sleep):
    client = make_mock_client(lambda r: httpx.Response(422))
    with pytest.raises(http.FetchError):
        GitHubRepos(config["sources"]["github"], sleep=no_sleep).fetch(client, NOW)


def test_github_sends_token_when_available(config, monkeypatch, no_sleep):
    monkeypatch.setenv("GITHUB_TOKEN", "t0k")
    seen = {}

    def handler(request):
        seen["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json={"items": []})

    GitHubRepos(config["sources"]["github"], sleep=no_sleep).fetch(make_mock_client(handler), NOW)
    assert seen["auth"] == "Bearer t0k"


# ------------------------------------------------------------------- Lobsters


def test_lobsters_parses_rss_and_merges_tags(config, no_sleep):
    items = Lobsters(config["sources"]["lobsters"], sleep=no_sleep).fetch(
        make_mock_client(make_handler()), NOW
    )
    # 4 tag cùng trả một fixture -> gộp, không nhân bản
    assert 0 < len(items) <= 4
    first = items[0]
    assert first.source == "lobsters" and first.category == "dev_news"
    assert first.url.startswith("http") and "lobste.rs/s/" not in first.url  # link bài gốc
    assert first.summary == ""  # RSS chỉ có link bình luận, không bịa tóm tắt


def test_lobsters_drops_items_older_than_window(config, no_sleep):
    from datetime import timedelta

    far_future = NOW + timedelta(days=30)
    items = Lobsters(config["sources"]["lobsters"], sleep=no_sleep).fetch(
        make_mock_client(make_handler()), far_future
    )
    assert items == []


# --------------------------------------------------------------------- dev.to


def test_devto_parses_fixture(config, no_sleep):
    items = DevTo(config["sources"]["devto"], sleep=no_sleep).fetch(
        make_mock_client(make_handler()), NOW
    )
    raw = fixture_json("devto.json")
    assert len(items) == len(raw)  # 4 tag cùng fixture -> gộp theo URL
    assert items[0].metrics["reactions"] == raw[0]["public_reactions_count"]
    assert items[0].tags and all(t == t.lower() for t in items[0].tags)


def test_devto_non_list_payload_counts_as_failure(config, no_sleep):
    client = make_mock_client(lambda r: httpx.Response(200, json={"error": "x"}))
    with pytest.raises(http.FetchError):
        DevTo(config["sources"]["devto"], sleep=no_sleep).fetch(client, NOW)


# ---------------------------------------------------------------------- arXiv


def test_arxiv_url_strips_version():
    assert abs_url("http://arxiv.org/abs/2611.41906v3") == "https://arxiv.org/abs/2611.41906"
    assert abs_url("/abs/2611.41906") == "https://arxiv.org/abs/2611.41906"


def test_arxiv_single_request_with_all_categories(config):
    seen = []

    def handler(request):
        seen.append(dict(request.url.params))
        return make_handler()(request)

    items = Arxiv(config["sources"]["arxiv"]).fetch(make_mock_client(handler), NOW)
    assert len(seen) == 1  # luật arXiv: không dồn request
    assert seen[0]["search_query"] == "cat:cs.CL OR cat:cs.LG OR cat:cs.AI"
    assert seen[0]["sortBy"] == "submittedDate"
    assert items and all(
        "\n" not in i.title and i.url.startswith("https://arxiv.org/abs/") for i in items
    )
    assert all(i.category == "paper" and i.summary for i in items)


def test_arxiv_falls_back_to_official_feed_when_api_is_blocked(config, caplog):
    cfg = {**config["sources"]["arxiv"], "max_age_days": 3650}
    seen = []

    def handler(request):
        seen.append(request.url.host)
        return make_handler(fail={"export.arxiv.org"})(request)

    with caplog.at_level("WARNING"):
        items = Arxiv(cfg, retries=0).fetch(make_mock_client(handler), NOW)
    assert seen == ["export.arxiv.org", "rss.arxiv.org"]  # thử API trước, rồi mới dùng feed
    assert len(items) == 3  # fixture có 3 mục new + 1 cross + 1 replace: chỉ giữ 'new'
    assert all(i.url.startswith("https://arxiv.org/abs/") and "v1" not in i.url for i in items)
    assert all(i.summary and not i.summary.startswith("arXiv:") for i in items)
    assert "dùng feed chính thức" in caplog.text


def test_arxiv_feed_fallback_failure_is_reported(config):
    handler = make_handler(fail={"export.arxiv.org", "rss.arxiv.org"})
    with pytest.raises(http.FetchError):
        Arxiv(config["sources"]["arxiv"], retries=0).fetch(make_mock_client(handler), NOW)


# ------------------------------------------------------------------- HF papers


def test_hf_papers_link_to_arxiv_and_keep_upvotes(config):
    items = HfPapers(config["sources"]["hf_papers"]).fetch(make_mock_client(make_handler()), NOW)
    raw = fixture_json("hf_daily_papers.json")
    assert len(items) == len(raw)
    assert items[0].url == f"https://arxiv.org/abs/{raw[0]['paper']['id']}"
    assert items[0].metrics["upvotes"] == raw[0]["paper"]["upvotes"]


def test_hf_papers_skips_malformed_rows_instead_of_failing(config):
    rows = [
        {"paper": {"id": "2611.00001", "publishedAt": "2026-12-01T00:00:00.000Z", "title": "T"}},
        {"paper": None},
        {"nonsense": 1},
        "str",
        {"paper": {"id": "x"}},
    ]
    client = make_mock_client(lambda r: httpx.Response(200, json=rows))
    items = HfPapers(config["sources"]["hf_papers"]).fetch(client, NOW)
    assert [i.title for i in items] == ["T"]


def test_hf_papers_non_list_is_a_failure(config):
    client = make_mock_client(lambda r: httpx.Response(200, json={"moved": True}))
    with pytest.raises(http.FetchError):
        HfPapers(config["sources"]["hf_papers"]).fetch(client, NOW)


# ------------------------------------------------------------------------ RSS


def _feed(config, name):
    cfg = config["sources"]["rss"]
    shared = {k: v for k, v in cfg.items() if k not in ("enabled", "feeds")}
    feed = next(f for f in cfg["feeds"] if f["name"] == name)
    return RssFeed(feed, shared)


@pytest.mark.parametrize("name", ["openai", "huggingface", "nvidia"])
def test_rss_and_atom_feeds_parse(config, name):
    adapter = _feed(config, name)
    assert adapter.name == f"rss:{name}"
    items = adapter.fetch(make_mock_client(make_handler()), NOW)
    assert items, f"fixture {name} phải có item trong cửa sổ {adapter.config['max_age_days']} ngày"
    for item in items:
        assert item.category == "ai_news" and item.url.startswith("http")
        assert item.source == f"rss:{name}"
        assert len(item.summary) <= 300


def test_rss_respects_age_window_and_limit(config):
    from datetime import timedelta

    adapter = _feed(config, "openai")
    assert adapter.fetch(make_mock_client(make_handler()), NOW + timedelta(days=60)) == []
    adapter.config["limit_per_feed"] = 1
    assert len(adapter.fetch(make_mock_client(make_handler()), NOW)) == 1


def test_rss_garbage_is_reported_as_failure(config):
    client = make_mock_client(lambda r: httpx.Response(200, text="<html>not a feed"))
    with pytest.raises(http.FetchError):
        _feed(config, "openai").fetch(client, NOW)


# ------------------------------------------------------------------ nguồn Quant (ADR-0006)


def test_arxiv_quant_uses_official_feed_when_api_is_blocked_and_marks_category(config, no_sleep):
    from crawler.adapters.arxiv import ArxivQuant

    adapter = ArxivQuant(config["sources"]["arxiv_quant"], retries=0, sleep=no_sleep)
    items = adapter.fetch(make_mock_client(make_handler()), NOW)
    assert adapter.name == "arxiv_quant"
    assert len(items) == 6 and all(i.category == "quant" for i in items)
    assert all(i.url.startswith("https://arxiv.org/abs/") for i in items)


def test_arxiv_requests_are_spaced_at_least_three_seconds(config, monkeypatch):
    """Luật arXiv: <= 1 request / 3 giây, tính chung giữa truy vấn cs.* và q-fin."""
    from crawler.adapters import arxiv as arxiv_module
    from crawler.adapters.arxiv import Arxiv, ArxivQuant

    clock = [1000.0]
    monkeypatch.setattr(arxiv_module.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(Arxiv, "_last_request", 0.0)
    slept: list[float] = []

    def sleep(seconds: float) -> None:
        slept.append(seconds)
        clock[0] += seconds

    client = make_mock_client(make_handler())
    Arxiv(config["sources"]["arxiv"], retries=0, sleep=sleep).fetch(client, NOW)
    clock[0] += 1.0  # chỉ 1 giây trôi qua trước truy vấn q-fin
    ArxivQuant(config["sources"]["arxiv_quant"], retries=0, sleep=sleep).fetch(client, NOW)
    assert slept and slept[0] == pytest.approx(2.1)  # chờ bù cho đủ 3,1 giây
    assert all(s >= 0 for s in slept)


def test_github_quant_returns_quant_category_and_uses_quant_topics(config, no_sleep):
    from crawler.adapters.github import GitHubQuant

    seen: list[str] = []

    def handler(request):
        seen.append(request.url.params["q"])
        return make_handler()(request)

    adapter = GitHubQuant(config["sources"]["github_quant"], retries=0, sleep=no_sleep)
    items = adapter.fetch(make_mock_client(handler), NOW)
    assert adapter.name == "github_quant"
    assert items and all(i.category == "quant" and "stars" in i.metrics for i in items)
    assert [q.split()[0] for q in seen] == [
        "topic:quantitative-finance",
        "topic:algorithmic-trading",
        "topic:backtesting",
    ]


@pytest.mark.parametrize("name", ["quantocracy", "quantpedia", "quantinsti"])
def test_quant_blog_feeds_parse_with_quant_category_and_longer_window(config, no_sleep, name):
    cfg = config["sources"]["rss"]
    feed = next(f for f in cfg["feeds"] if f["name"] == name)
    shared = {k: v for k, v in cfg.items() if k not in ("enabled", "feeds")}
    adapter = RssFeed(feed, shared, retries=0, sleep=no_sleep)
    items = adapter.fetch(make_mock_client(make_handler()), NOW)
    assert adapter.name == f"rss:{name}"
    assert items and all(i.category == "quant" for i in items)
    assert all(i.url.startswith("http") for i in items)
