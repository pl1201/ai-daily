"""Hugging Face Daily Papers.

CẢNH BÁO: endpoint /api/daily_papers không có trong tài liệu Hub chính thức (docs/sources.md),
nên có thể đổi không báo trước. Adapter kiểm tra từng trường và bỏ qua item hỏng thay vì vỡ.
Link trỏ về arXiv (bài gốc) để khử trùng lặp với nguồn arXiv.
"""

from __future__ import annotations

from datetime import datetime

import httpx

from crawler import http
from crawler.adapters.arxiv import abs_url
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import clean_text, make_id, parse_iso, short_summary

API = "https://huggingface.co/api/daily_papers"


class HfPapers(Adapter):
    name = "hf_papers"

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        resp = http.get(
            client,
            API,
            params={"limit": self.config["limit"]},
            retries=self.retries,
            sleep=self.sleep,
        )
        try:
            rows = resp.json()
            if not isinstance(rows, list):
                raise ValueError("không phải danh sách")
        except ValueError as exc:
            raise http.FetchError(f"{API}: phản hồi không đúng dạng ({exc})") from exc

        items: list[Item] = []
        for row in rows:
            paper = row.get("paper") if isinstance(row, dict) else None
            if not isinstance(paper, dict) or not paper.get("id") or not paper.get("publishedAt"):
                continue
            title = " ".join((paper.get("title") or row.get("title") or "").split())
            if not title:
                continue
            url = abs_url(f"/abs/{paper['id']}")
            tags = ["hf-daily-papers"] + (["has-code"] if paper.get("githubRepo") else [])
            item = Item(
                id=make_id(url),
                title=title,
                url=url,
                source=self.name,
                category=self.config["category"],
                published_at=parse_iso(paper["publishedAt"]),
                metrics={"upvotes": int(paper.get("upvotes") or 0)},
                tags=tags,
                summary=short_summary(paper.get("summary") or row.get("summary")),
            )
            item._abstract = clean_text(paper.get("summary") or row.get("summary"))
            items.append(item)
        return items
