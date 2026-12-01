"""Chạy toàn bộ pipeline: adapters -> dedupe -> rank -> ghi file ngày."""

from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import httpx

from crawler.adapters.base import Adapter
from crawler.adapters.github import GitHubRepos
from crawler.adapters.hackernews import HackerNews
from crawler.models import DailyData, Item, RunInfo, SourceStatus
from crawler.pipeline.dedupe import dedupe
from crawler.pipeline.rank import rank
from crawler.storage import previous_stars
from crawler.util import utc_now, vn_date

log = logging.getLogger("crawler")

REGISTRY: dict[str, type[Adapter]] = {"hackernews": HackerNews, "github": GitHubRepos}


class AllSourcesFailed(Exception):
    """Mọi nguồn đều lỗi: workflow phải fail để GitHub gửi email."""


def build_adapters(config: dict, sleep: Callable[[float], None] = time.sleep) -> list[Adapter]:
    retries = config.get("http", {}).get("retries", 3)
    adapters = []
    for name, cfg in config["sources"].items():
        if not cfg.get("enabled", True):
            continue
        if name not in REGISTRY:
            raise KeyError(f"Nguồn '{name}' trong sources.yaml chưa có adapter")
        adapters.append(REGISTRY[name](cfg, retries=retries, sleep=sleep))
    return adapters


def run(
    config: dict,
    client: httpx.Client,
    data_dir: Path,
    *,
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

    if statuses and all(s.status == "failed" for s in statuses.values()):
        raise AllSourcesFailed("; ".join(f"{n}: {s.error}" for n, s in statuses.items()))
    if not statuses:
        raise AllSourcesFailed("Không có nguồn nào được bật trong config/sources.yaml")

    items = dedupe(items)
    day = vn_date(now)
    sections = rank(items, config.get("max_items_per_section", 15))

    # "Sao tăng nhanh": so với file ngày gần nhất trước đó.
    before = previous_stars(data_dir, day)
    rising: list[Item] = []
    for repo in sections.repos:
        if repo.id in before:
            delta = int(repo.metrics["stars"]) - before[repo.id]
            repo.metrics["stars_delta"] = delta
            if delta > 0:
                rising.append(repo.model_copy(deep=True))
    rising.sort(key=lambda r: -r.metrics["stars_delta"])

    return DailyData(
        date=day,
        generated_at=now,
        run=RunInfo(
            run_id=uuid.uuid4().hex[:12],
            trigger=trigger,  # type: ignore[arg-type]
            duration_s=round(time.monotonic() - started, 2),
        ),
        sources=statuses,
        sections=sections,
        rising_repos=rising[:10],
    )
