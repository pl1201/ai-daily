"""RSS/Atom của blog chính thức. Mỗi feed là một adapter riêng (`rss:<tên>`) để /status thấy từng feed.

Chỉ lấy tiêu đề, link, ngày, mô tả ngắn có sẵn trong feed. Không tải trang bài viết.
"""

from __future__ import annotations

from datetime import datetime, timedelta

import httpx

from crawler import http
from crawler.adapters import feed
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import make_id


class RssFeed(Adapter):
    def __init__(self, feed_cfg: dict, shared: dict, **kwargs) -> None:
        super().__init__({**shared, **feed_cfg}, **kwargs)
        self.name = f"rss:{feed_cfg['name']}"

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        cfg = self.config
        resp = http.get(client, cfg["url"], retries=self.retries, sleep=self.sleep)
        parsed = feed.parse(resp.content)
        if parsed.bozo and not parsed.entries:
            raise http.FetchError(f"{cfg['url']}: không đọc được feed ({parsed.bozo_exception})")

        oldest = now - timedelta(days=cfg["max_age_days"])
        items: list[Item] = []
        for entry in parsed.entries:
            url = (entry.get("link") or "").strip()
            title = feed.clean_title(entry.get("title"))
            if not url.startswith("http") or not title:
                continue
            published = feed.entry_datetime(entry, now)
            if published < oldest:
                continue
            items.append(
                Item(
                    id=make_id(url),
                    title=title,
                    url=url,
                    source=self.name,
                    category=cfg["category"],
                    published_at=published,
                    tags=feed.entry_tags(entry),
                    summary=feed.entry_summary(entry),
                )
            )
            if len(items) >= cfg["limit_per_feed"]:
                break
        return items
