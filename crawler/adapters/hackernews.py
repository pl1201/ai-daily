"""Hacker News qua Algolia. Một request: bài trong 24 giờ qua có >= min_points điểm.

Endpoint và giới hạn: docs/sources.md. Firebase là phương án dự phòng (chưa cần).
"""

from __future__ import annotations

from datetime import datetime, timedelta

import httpx

from crawler import http
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import make_id, parse_iso

ALGOLIA = "https://hn.algolia.com/api/v1/search"
ITEM_URL = "https://news.ycombinator.com/item?id={id}"


class HackerNews(Adapter):
    name = "hackernews"

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        since = int((now - timedelta(hours=24)).timestamp())
        params = {
            "tags": "story",
            "numericFilters": f"created_at_i>{since},points>={self.config['min_points']}",
            "hitsPerPage": self.config["hits"],
        }
        resp = http.get(client, ALGOLIA, params=params, retries=self.retries, sleep=self.sleep)
        try:
            hits = resp.json()["hits"]
        except (ValueError, KeyError) as exc:
            raise http.FetchError(f"{ALGOLIA}: phản hồi không đúng dạng ({exc})") from exc

        items: list[Item] = []
        for hit in hits:
            title = (hit.get("title") or "").strip()
            object_id = hit.get("objectID")
            if not title or not object_id:
                continue
            discussion = ITEM_URL.format(id=object_id)
            url = hit.get("url") or discussion  # Ask HN/Show HN không có url ngoài
            points = int(hit.get("points") or 0)
            comments = int(hit.get("num_comments") or 0)
            items.append(
                Item(
                    id=make_id(url),
                    title=title,
                    url=url,
                    source=self.name,
                    category=self.config["category"],
                    published_at=parse_iso(hit["created_at"]),
                    metrics={"points": points, "comments": comments},
                    tags=["hacker-news"],
                    # HN không có mô tả; chỉ nêu số liệu thật, không bịa nội dung bài.
                    summary=f"{points} điểm, {comments} bình luận trên Hacker News.",
                )
            )
        return items
