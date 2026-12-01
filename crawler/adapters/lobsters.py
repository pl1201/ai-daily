"""Lobsters qua RSS theo tag. RSS không có điểm số nên chỉ dùng độ mới và từ khóa để xếp hạng."""

from __future__ import annotations

from datetime import datetime, timedelta

import httpx

from crawler import http
from crawler.adapters import feed
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import make_id

FEED_URL = "https://lobste.rs/t/{tag}.rss"


class Lobsters(Adapter):
    name = "lobsters"

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        cfg = self.config
        oldest = now - timedelta(days=cfg["max_age_days"])
        by_id: dict[str, Item] = {}
        errors: list[str] = []

        for i, tag in enumerate(cfg["tags"]):
            if i:
                self.sleep(cfg.get("delay_between_requests_s", 1))
            url = FEED_URL.format(tag=tag)
            try:
                resp = http.get(client, url, retries=self.retries, sleep=self.sleep)
            except http.FetchError as exc:
                errors.append(str(exc))
                continue
            for entry in feed.parse(resp.content).entries:
                link = (entry.get("link") or entry.get("comments") or "").strip()
                title = feed.clean_title(entry.get("title"))
                published = feed.entry_datetime(entry, now)
                if not link.startswith("http") or not title or published < oldest:
                    continue
                item = Item(
                    id=make_id(link),
                    title=title,
                    url=link,
                    source=self.name,
                    category=cfg["category"],
                    published_at=published,
                    # Mô tả trong RSS của Lobsters chỉ là link bình luận, nên không dùng làm tóm tắt.
                    tags=feed.entry_tags(entry),
                )
                if item.id in by_id:
                    by_id[item.id].tags = list(dict.fromkeys(by_id[item.id].tags + item.tags))[:8]
                else:
                    by_id[item.id] = item

        if not by_id and errors:
            raise http.FetchError("; ".join(errors))
        return list(by_id.values())
