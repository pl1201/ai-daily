"""arXiv API: một request duy nhất cho cả 3 category.

Luật (docs/sources.md): <= 1 request / 3 giây, một kết nối, không lưu/phục vụ PDF.
Chỉ lưu metadata (tiêu đề, abstract rút gọn, link abs).
"""

from __future__ import annotations

import logging
import re
import time
from datetime import datetime, timedelta

import httpx

from crawler import http
from crawler.adapters import feed
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import clean_text, make_id, short_summary

log = logging.getLogger("crawler.arxiv")

API = "https://export.arxiv.org/api/query"
FEED = "https://rss.arxiv.org/atom/"  # feed chính thức theo category, cập nhật mỗi ngày (info.arxiv.org/help/rss.html)
_VERSION = re.compile(r"v\d+$")
MIN_GAP_S = 3.1  # luật arXiv: <= 1 request / 3 giây, tính chung cho mọi truy vấn của ta


def abs_url(entry_id: str) -> str:
    """http://arxiv.org/abs/2611.41906v1 -> https://arxiv.org/abs/2611.41906 (bỏ phiên bản)."""
    paper_id = _VERSION.sub("", entry_id.rstrip("/").rsplit("/abs/", 1)[-1])
    return f"https://arxiv.org/abs/{paper_id}"


class Arxiv(Adapter):
    name = "arxiv"
    _last_request = 0.0  # dùng chung giữa các adapter arXiv (cs.* và q-fin)

    def _throttle(self) -> None:
        wait = MIN_GAP_S - (time.monotonic() - Arxiv._last_request)
        if wait > 0:
            self.sleep(wait)
        Arxiv._last_request = time.monotonic()

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        cfg = self.config
        params = {
            "search_query": cfg["query"],
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "start": 0,
            "max_results": cfg["max_results"],
        }
        self._throttle()
        try:
            resp = http.get(client, API, params=params, retries=self.retries, sleep=self.sleep)
        except http.FetchError as exc:
            # API thỉnh thoảng trả 403/429 (CDN chặn theo tần suất hoặc IP). Feed chính thức là đường dự phòng.
            log.warning("arXiv API lỗi (%s); dùng feed chính thức %s", exc, FEED)
            return self._fetch_feed(client, now)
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
            item = Item(
                id=make_id(url),
                title=title,
                url=url,
                source=self.name,
                category=cfg["category"],
                published_at=published,
                tags=feed.entry_tags(entry, limit=4),
                summary=feed.entry_summary(entry),
            )
            item._abstract = clean_text(entry.get("summary"))
            items.append(item)
        return items

    def _fetch_feed(self, client: httpx.Client, now: datetime) -> list[Item]:
        """Dự phòng: feed Atom theo category, chỉ lấy mục mới công bố (Announce Type: new)."""
        cfg = self.config
        cats = re.findall(r"cat:([\w.\-]+)", cfg["query"])
        if not cats:
            raise http.FetchError("không tách được category từ query để dùng feed dự phòng")
        url = FEED + "+".join(cats)
        self._throttle()
        resp = http.get(client, url, retries=self.retries, sleep=self.sleep)
        parsed = feed.parse(resp.content)
        if parsed.bozo and not parsed.entries:
            raise http.FetchError(f"{url}: không đọc được Atom ({parsed.bozo_exception})")

        oldest = now - timedelta(days=cfg["max_age_days"])
        items: list[Item] = []
        for entry in parsed.entries:
            summary = entry.get("summary") or ""
            m = re.match(
                r"\s*arXiv:\S+\s+Announce Type:\s*([\w-]+)\s+Abstract:\s*(.*)", summary, re.S
            )
            if not m or m.group(1) != "new":
                continue  # bỏ cross-list, replace
            link, title = entry.get("link") or "", feed.clean_title(entry.get("title"))
            published = feed.entry_datetime(entry, now)
            if "/abs/" not in link or not title or published < oldest:
                continue
            url_abs = abs_url(link)
            item = Item(
                id=make_id(url_abs),
                title=title,
                url=url_abs,
                source=self.name,
                category=cfg["category"],
                published_at=published,
                tags=feed.entry_tags(entry, limit=4),
                summary=short_summary(m.group(2)),
            )
            item._abstract = clean_text(m.group(2))
            items.append(item)
            if len(items) >= cfg.get("feed_limit", 500):
                break
        return items


class ArxivQuant(Arxiv):
    """Cùng cơ chế với `Arxiv` nhưng cho các category q-fin (config `arxiv_quant`)."""

    name = "arxiv_quant"
