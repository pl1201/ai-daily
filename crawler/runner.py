"""Chạy toàn bộ pipeline: adapters -> dedupe -> lọc tin cũ -> rank -> ghi file ngày."""

from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import httpx

from crawler.adapters.arxiv import Arxiv, ArxivQuant
from crawler.adapters.base import Adapter
from crawler.adapters.devto import DevTo
from crawler.adapters.github import GitHubQuant, GitHubRepos
from crawler.adapters.hackernews import HackerNews
from crawler.adapters.hf_papers import HfPapers
from crawler.adapters.lobsters import Lobsters
from crawler.adapters.rss import RssFeed
from crawler.agent import editor as agent_editor
from crawler.agent.providers import Provider
from crawler.lessons import Lesson, LintError, Term, load_all, schedule
from crawler.models import DailyData, Item, RunInfo, SourceStatus
from crawler.pipeline.dedupe import dedupe
from crawler.pipeline.link import link
from crawler.pipeline.rank import Interests, rank
from crawler.storage import all_items, load_previous, previous_stars
from crawler.util import utc_now, vn_date

log = logging.getLogger("crawler")

REGISTRY: dict[str, type[Adapter]] = {
    "hackernews": HackerNews,
    "lobsters": Lobsters,
    "devto": DevTo,
    "github": GitHubRepos,
    "arxiv": Arxiv,
    "hf_papers": HfPapers,
    "arxiv_quant": ArxivQuant,
    "github_quant": GitHubQuant,
}

# Tin/paper đã hiện hôm trước thì không lặp lại. Repo thì có (cần theo dõi sao tăng).
NO_REPEAT_CATEGORIES = {"dev_news", "ai_news", "paper", "quant"}


@dataclass(frozen=True)
class Content:
    """Bài học và thuật ngữ đã qua lint, dùng để liên kết và chọn bài của ngày."""

    lessons: list[Lesson]
    terms: list[Term]


def load_content() -> Content | None:
    """Lỗi nội dung không được làm hỏng bản tin: ghi cảnh báo và chạy tiếp không có phần học."""
    try:
        lessons, terms = load_all()
    except LintError as exc:
        log.warning("bỏ qua bài học/thuật ngữ vì lint lỗi:\n%s", exc)
        return None
    return Content(lessons, terms)


class AllSourcesFailed(Exception):
    """Mọi nguồn đều lỗi: workflow phải fail để GitHub gửi email."""


def build_adapters(config: dict, sleep: Callable[[float], None] = time.sleep) -> list[Adapter]:
    retries = config.get("http", {}).get("retries", 3)
    adapters: list[Adapter] = []
    for name, cfg in config["sources"].items():
        if not cfg.get("enabled", True):
            continue
        if name == "rss":
            shared = {k: v for k, v in cfg.items() if k not in ("enabled", "feeds")}
            adapters.extend(
                RssFeed(feed, shared, retries=retries, sleep=sleep) for feed in cfg["feeds"]
            )
        elif name in REGISTRY:
            adapters.append(REGISTRY[name](cfg, retries=retries, sleep=sleep))
        else:
            raise KeyError(f"Nguồn '{name}' trong sources.yaml chưa có adapter")
    return adapters


def run(
    config: dict,
    client: httpx.Client,
    data_dir: Path,
    interests: Interests,
    *,
    content: Content | None = None,
    agent: Provider | None = None,
    agent_max_calls: int = 2,
    adapters: list[Adapter] | None = None,
    now: datetime | None = None,
    trigger: str = "local",
) -> DailyData:
    started = time.monotonic()
    now = now or utc_now()
    adapters = adapters if adapters is not None else build_adapters(config)

    statuses: dict[str, SourceStatus] = {}
    items: list[Item] = []
    for adapter in adapters:
        try:
            got = adapter.fetch(client, now)
        except Exception as exc:  # một nguồn hỏng không được làm hỏng cả lần chạy
            log.warning("nguồn %s lỗi: %s", adapter.name, exc)
            statuses[adapter.name] = SourceStatus(
                status="failed", error=str(exc)[:300], fetched_at=now
            )
            continue
        log.info("nguồn %s: %d item", adapter.name, len(got))
        statuses[adapter.name] = SourceStatus(status="ok", count=len(got), fetched_at=now)
        items.extend(got)

    if not statuses:
        raise AllSourcesFailed("Không có nguồn nào được bật trong config/sources.yaml")
    if all(s.status == "failed" for s in statuses.values()):
        raise AllSourcesFailed("; ".join(f"{n}: {s.error}" for n, s in statuses.items()))

    day = vn_date(now)
    prev = load_previous(data_dir, day)

    items = dedupe(items)
    if prev is not None:
        seen = {i.id for i in all_items(prev) if i.category in NO_REPEAT_CATEGORIES}
        before = len(items)
        items = [i for i in items if not (i.id in seen and i.category in NO_REPEAT_CATEGORIES)]
        log.info("bỏ %d item đã hiện hôm trước", before - len(items))

    if content is not None:
        link(items, content.lessons, content.terms)
    sections = rank(items, config.get("max_items_per_section", 15), interests, now)

    # "Sao tăng nhanh": so với file ngày gần nhất trước đó.
    stars_before = previous_stars(prev)
    rising: list[Item] = []
    for repo in sections.repos:
        if repo.id in stars_before:
            delta = int(repo.metrics["stars"]) - stars_before[repo.id]
            repo.metrics["stars_delta"] = delta
            if delta > 0:
                rising.append(repo.model_copy(deep=True))
    rising.sort(key=lambda r: -r.metrics["stars_delta"])

    daily = DailyData(
        date=day,
        generated_at=now,
        run=RunInfo(
            run_id=uuid.uuid4().hex[:12],
            trigger=trigger,  # type: ignore[arg-type]
            duration_s=round(time.monotonic() - started, 2),
        ),
        sources=statuses,
        lesson_of_the_day=schedule(content.lessons, day) if content else None,
        sections=sections,
        rising_repos=rising[:10],
    )
    if agent is not None and agent.name != "none":
        result = agent_editor.edit(
            daily,
            agent,
            {lsn.slug: lsn.meta.title for lsn in content.lessons} if content else {},
            {term.slug: term.meta.term for term in content.terms} if content else {},
            max_calls=agent_max_calls,
        )
        if result is None:
            log.warning("agent không cho kết quả dùng được: dùng tóm tắt mặc định")
        else:
            agent_editor.apply(daily, result, agent)
            log.info(
                "agent: %d lần gọi, %d mục có 'vì sao đáng đọc', loại: %s",
                result.calls,
                len(result.why_read),
                result.dropped or "không",
            )
    return daily
