import httpx
import pytest

from crawler import http
from crawler.adapters.github import GitHubRepos
from crawler.adapters.hackernews import HackerNews
from tests.conftest import NOW, fixture_json, make_mock_client, routing_handler


def test_hackernews_parses_fixture(config):
    adapter = HackerNews(config["sources"]["hackernews"])
    items = adapter.fetch(make_mock_client(routing_handler()), NOW)
    raw = fixture_json("hn_algolia.json")["hits"]
    assert 0 < len(items) <= len(raw)
    first = items[0]
    assert first.source == "hackernews" and first.category == "dev_news"
    assert first.metrics["points"] == raw[0]["points"]
    assert first.url.startswith("http")
    assert len(first.id) == 12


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


def test_github_merges_same_repo_across_topics(config, no_sleep):
    adapter = GitHubRepos(config["sources"]["github"], sleep=no_sleep)
    items = adapter.fetch(make_mock_client(routing_handler()), NOW)
    n_topics = len(config["sources"]["github"]["topics"])
    raw = fixture_json("github_search.json")["items"]
    assert len(items) == len(raw)  # 5 topic trả cùng fixture -> gộp còn 1 lần mỗi repo
    assert all(i.category == "repo" and "stars" in i.metrics for i in items)
    assert len(no_sleep) == n_topics - 1  # nghỉ giữa các request, không nghỉ trước request đầu


def test_github_query_has_created_and_topic(config, no_sleep):
    queries = []

    def handler(request):
        queries.append(request.url.params["q"])
        return httpx.Response(200, json={"items": []})

    GitHubRepos(config["sources"]["github"], sleep=no_sleep).fetch(make_mock_client(handler), NOW)
    assert queries[0].startswith("topic:llm created:>=2026-11-24")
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
    assert items  # các topic còn lại vẫn có dữ liệu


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
