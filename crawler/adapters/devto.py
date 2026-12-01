"""dev.to (Forem API v1), đọc công khai không cần khóa. Mỗi tag một request."""

from __future__ import annotations

from datetime import datetime

import httpx

from crawler import http
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import make_id, parse_iso, short_summary

API = "https://dev.to/api/articles"


class DevTo(Adapter):
    name = "devto"

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        cfg = self.config
        by_id: dict[str, Item] = {}
        errors: list[str] = []

        for i, tag in enumerate(cfg["tags"]):
            if i:
                self.sleep(cfg.get("delay_between_requests_s", 1))
            params = {"tag": tag, "top": cfg["top_days"], "per_page": cfg["per_page"]}
            try:
                articles = http.get(
                    client, API, params=params, retries=self.retries, sleep=self.sleep
                ).json()
                if not isinstance(articles, list):
                    raise ValueError("phản hồi không phải danh sách")
            except (http.FetchError, ValueError) as exc:
                errors.append(f"{tag}: {exc}")
                continue
            for art in articles:
                url, title = art.get("url"), (art.get("title") or "").strip()
                stamp = art.get("published_timestamp")
                if not url or not title or not stamp:
                    continue
                tags = [t.lower() for t in art.get("tag_list") or []][:8]
                item = Item(
                    id=make_id(url),
                    title=title,
                    url=url,
                    source=self.name,
                    category=cfg["category"],
                    published_at=parse_iso(stamp),
                    metrics={
                        "reactions": int(art.get("public_reactions_count") or 0),
                        "comments": int(art.get("comments_count") or 0),
                    },
                    tags=tags,
                    summary=short_summary(art.get("description")),
                )
                if item.id in by_id:
                    by_id[item.id].tags = list(dict.fromkeys(by_id[item.id].tags + tags))[:8]
                else:
                    by_id[item.id] = item

        if not by_id and errors:
            raise http.FetchError("; ".join(errors))
        return list(by_id.values())
