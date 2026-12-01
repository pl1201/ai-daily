"""arXiv API: một request duy nhất cho cả 3 category.

Luật (docs/sources.md): <= 1 request / 3 giây, một kết nối, không lưu/phục vụ PDF.
Chỉ lưu metadata (tiêu đề, abstract rút gọn, link abs).
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta

import httpx

from crawler import http
from crawler.adapters import feed
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import make_id

API = "https://export.arxiv.org/api/query"
_VERSION = re.compile(r"v\d+$")


def abs_url(entry_id: str) -> str:
    """http://arxiv.org/abs/2611.41906v1 -> https://arxiv.org/abs/2611.41906 (bỏ phiên bản)."""
    paper_id = _VERSION.sub("", entry_id.rstrip("/").rsplit("/abs/", 1)[-1])
    return f"https://arxiv.org/abs/{paper_id}"


class Arxiv(Adapter):
    name = "arxiv"

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        cfg = self.config
        params = {
            "search_query": cfg["query"],
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "start": 0,
            "max_results": cfg["max_results"],
        }
        resp = http.get(client, API, params=params, retries=self.retries, sleep=self.sleep)
        parsed = feed.parse(resp.content)
        if parsed.bozo and not parsed.entries:
            raise http.FetchError(f"{API}: không đọc được Atom ({parsed.bozo_exception})")

        oldest = now - timedelta(days=cfg["max_age_days"])
        items: list[Item] = []
        for entry in parsed.entries:
            entry_id = entry.get("id") or ""
            title = feed.clean_title(entry.get("title"))
            published = feed.entry_datetime(entry, now)
            if "/abs/" not in entry_id or not title or published < oldest:
                continue
            url = abs_url(entry_id)
            items.append(
                Item(
                    id=make_id(url),
                    title=title,
                    url=url,
                    source=self.name,
                    category=cfg["category"],
                    published_at=published,
                    tags=feed.entry_tags(entry, limit=4),
                    summary=feed.entry_summary(entry),
                )
            )
        return items
