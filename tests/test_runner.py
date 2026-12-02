import json
from datetime import timedelta

import httpx
import pytest

from crawler import storage
from crawler.models import DailyData
from crawler.runner import AllSourcesFailed, build_adapters, run
from tests.conftest import NOW, make_mock_client
from tests.routing import make_handler


def adapters(config, no_sleep):
    config = {**config, "http": {**config["http"], "retries": 0}}
    return build_adapters(config, sleep=no_sleep)


def do_run(config, interests, tmp_path, no_sleep, *, now=NOW, **handler_kwargs):
    return run(
        config,
        make_mock_client(make_handler(**handler_kwargs)),
        tmp_path,
        interests,
        adapters=adapters(config, no_sleep),
        now=now,
    )


def test_all_enabled_sources_are_built_with_one_adapter_per_rss_feed(config, no_sleep):
    names = [a.name for a in adapters(config, no_sleep)]
    assert {"hackernews", "lobsters", "devto", "github", "arxiv", "hf_papers"} <= set(names)
    assert sum(n.startswith("rss:") for n in names) == len(config["sources"]["rss"]["feeds"])


def test_full_run_produces_valid_day_with_every_section(config, interests, tmp_path, no_sleep):
    day = do_run(config, interests, tmp_path, no_sleep)
    assert day.date.isoformat() == "2026-12-02"  # 23:07 UTC = 06:07 hôm sau theo giờ VN
    assert all(s.status == "ok" for s in day.sources.values()), day.sources
    s = day.sections
    assert s.dev_news and s.ai_news and s.repos and s.papers
    assert all(i.category == "paper" for i in s.papers)
    # paper có trên cả arXiv và HF Daily Papers chỉ hiện một lần
    urls = [i.url for i in s.papers]
    assert len(urls) == len(set(urls))
    path = storage.write_day(tmp_path, day)
    assert path.name == "2026-12-02.json"
    index = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    assert index["latest"] == "2026-12-02" and index["days"][0]["items"] > 10


def test_one_source_failing_does_not_break_run(config, interests, tmp_path, no_sleep):
    day = do_run(config, interests, tmp_path, no_sleep, fail={"hn.algolia.com"})
    assert day.sources["hackernews"].status == "failed" and day.sources["hackernews"].error
    assert day.sources["github"].status == "ok"
    assert day.sections.repos
    storage.write_day(tmp_path, day)
    index = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    assert index["days"][0]["sources_failed"] == ["hackernews"]


def test_one_rss_feed_failing_is_isolated(config, interests, tmp_path, no_sleep):
    day = do_run(config, interests, tmp_path, no_sleep, fail={"openai.com"})
    assert day.sources["rss:openai"].status == "failed"
    assert day.sources["rss:huggingface"].status == "ok"


def test_all_sources_failing_raises(config, interests, tmp_path, no_sleep):
    with pytest.raises(AllSourcesFailed):
        run(
            config,
            make_mock_client(lambda request: httpx.Response(503)),
            tmp_path,
            interests,
            adapters=adapters(config, no_sleep),
            now=NOW,
        )


def test_unknown_source_in_config_is_reported(config):
    bad = {**config, "sources": {"nonexistent": {"enabled": True}}}
    with pytest.raises(KeyError, match="nonexistent"):
        build_adapters(bad)


def test_disabled_source_is_skipped(config, no_sleep):
    cfg = {**config, "sources": {**config["sources"], "hackernews": {"enabled": False}}}
    assert "hackernews" not in [a.name for a in build_adapters(cfg, sleep=no_sleep)]


def test_news_seen_yesterday_is_not_repeated_but_repos_are(config, interests, tmp_path, no_sleep):
    first = do_run(config, interests, tmp_path, no_sleep)
    assert first.rising_repos == []  # ngày đầu tiên chưa có gì để so
    storage.write_day(tmp_path, first)

    second = do_run(
        config, interests, tmp_path, no_sleep, now=NOW + timedelta(days=1), extra_stars=50
    )
    yesterday = {i.id for i in storage.all_items(first) if i.category != "repo"}
    today = {i.id for i in storage.all_items(second) if i.category != "repo"}
    assert not (yesterday & today), "tin/paper đã hiện hôm trước không được lặp lại"
    assert second.sections.repos, "repo vẫn phải hiện để theo dõi sao"
    assert second.rising_repos
    assert all(r.metrics["stars_delta"] == 50 for r in second.rising_repos)
    assert isinstance(DailyData.model_validate(json.loads(second.model_dump_json())), DailyData)


def test_corrupt_previous_file_does_not_break_run(config, interests, tmp_path, no_sleep):
    (tmp_path / "2026-12-01.json").write_text("{not json", encoding="utf-8")
    day = do_run(config, interests, tmp_path, no_sleep)
    assert day.sections.dev_news


def test_quant_section_is_filled_and_does_not_leak_into_other_sections(
    config, interests, tmp_path, no_sleep
):
    day = do_run(config, interests, tmp_path, no_sleep)
    quant = day.sections.quant
    assert quant and all(i.category == "quant" for i in quant)
    assert {i.source for i in quant} >= {"arxiv_quant", "github_quant"}
    assert any(i.source.startswith("rss:quant") for i in quant)
    others = [
        *day.sections.dev_news,
        *day.sections.ai_news,
        *day.sections.repos,
        *day.sections.papers,
    ]
    assert not {i.id for i in quant} & {i.id for i in others}
    assert all(i.category != "quant" for i in others)


def test_quant_items_do_not_repeat_the_next_day(config, interests, tmp_path, no_sleep):
    first = do_run(config, interests, tmp_path, no_sleep)
    storage.write_day(tmp_path, first)
    second = do_run(config, interests, tmp_path, no_sleep, now=NOW + timedelta(days=1))
    repeated = {i.id for i in first.sections.quant} & {i.id for i in second.sections.quant}
    assert not repeated


def test_quant_source_failing_leaves_the_rest_intact(config, interests, tmp_path, no_sleep):
    day = do_run(
        config, interests, tmp_path, no_sleep, fail={"quantocracy.com", "rss.arxiv.org/atom/q-fin"}
    )
    assert day.sources["rss:quantocracy"].status == "failed"
    assert day.sources["arxiv_quant"].status == "failed"
    assert (
        day.sections.papers and day.sections.repos and day.sections.quant
    )  # còn repo quant, blog khác


def test_day_file_without_quant_section_is_still_valid(config, interests, tmp_path, no_sleep):
    """Tương thích ngược: file ngày cũ (trước mục Quant) không có `sections.quant` vẫn hợp lệ."""
    day = do_run(config, interests, tmp_path, no_sleep)
    payload = json.loads(day.model_dump_json())
    del payload["sections"]["quant"]
    assert DailyData.model_validate(payload).sections.quant == []
    storage._validate(
        payload, "daily.schema.json"
    )  # schema nghiêm ngặt vẫn chấp nhận file không có `quant`
