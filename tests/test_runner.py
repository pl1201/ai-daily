import json

import pytest

from crawler import storage
from crawler.models import DailyData
from crawler.runner import AllSourcesFailed, build_adapters, run
from tests.conftest import NOW, make_mock_client, routing_handler


def adapters(config, no_sleep):
    config = {**config, "http": {**config["http"], "retries": 0}}
    return build_adapters(config, sleep=no_sleep)


def test_full_run_produces_valid_day(config, tmp_path, no_sleep):
    day = run(
        config,
        make_mock_client(routing_handler()),
        tmp_path,
        adapters=adapters(config, no_sleep),
        now=NOW,
    )
    assert day.date.isoformat() == "2026-12-02"  # 23:07 UTC = 06:07 hôm sau theo giờ VN
    assert {n: s.status for n, s in day.sources.items()} == {"hackernews": "ok", "github": "ok"}
    assert day.sections.dev_news and day.sections.repos
    path = storage.write_day(tmp_path, day)
    assert path.name == "2026-12-02.json"
    assert (
        json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))["latest"] == "2026-12-02"
    )


def test_one_source_failing_does_not_break_run(config, tmp_path, no_sleep):
    day = run(
        config,
        make_mock_client(routing_handler(hn=False)),
        tmp_path,
        adapters=adapters(config, no_sleep),
        now=NOW,
    )
    assert day.sources["hackernews"].status == "failed"
    assert day.sources["hackernews"].error
    assert day.sources["github"].status == "ok"
    assert day.sections.repos and not day.sections.dev_news
    storage.write_day(tmp_path, day)
    index = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    assert index["days"][0]["sources_failed"] == ["hackernews"]


def test_all_sources_failing_raises(config, tmp_path, no_sleep):
    with pytest.raises(AllSourcesFailed):
        run(
            config,
            make_mock_client(routing_handler(hn=False, gh=False)),
            tmp_path,
            adapters=adapters(config, no_sleep),
            now=NOW,
        )


def test_unknown_source_in_config_is_reported(config):
    bad = {**config, "sources": {"nonexistent": {"enabled": True}}}
    with pytest.raises(KeyError, match="nonexistent"):
        build_adapters(bad)


def test_rising_repos_from_previous_day(config, tmp_path, no_sleep):
    first = run(
        config,
        make_mock_client(routing_handler()),
        tmp_path,
        adapters=adapters(config, no_sleep),
        now=NOW,
    )
    assert first.rising_repos == []  # ngày đầu tiên chưa có gì để so
    storage.write_day(tmp_path, first)

    # Hôm sau: cùng repo nhưng thêm 50 sao.
    def handler(request):
        import httpx

        from tests.conftest import fixture_json

        if request.url.host == "api.github.com":
            data = fixture_json("github_search.json")
            for it in data["items"]:
                it["stargazers_count"] += 50
            return httpx.Response(200, json=data)
        return routing_handler()(request)

    from datetime import timedelta

    second = run(
        config,
        make_mock_client(handler),
        tmp_path,
        adapters=adapters(config, no_sleep),
        now=NOW + timedelta(days=1),
    )
    assert second.rising_repos
    assert all(r.metrics["stars_delta"] == 50 for r in second.rising_repos)
    assert isinstance(DailyData.model_validate(json.loads(second.model_dump_json())), DailyData)
