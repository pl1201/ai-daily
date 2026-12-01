"""GitHub Search API: repo tạo trong N ngày gần nhất, theo topic, sắp theo sao.

Giới hạn (docs/sources.md): 30 request/phút có token, tối đa 1.000 kết quả/truy vấn.
Ta gọi mỗi topic một request, cách nhau `delay_between_requests_s`.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta

import httpx

from crawler import http
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import make_id, parse_iso, short_summary

SEARCH = "https://api.github.com/search/repositories"


class GitHubRepos(Adapter):
    name = "github"

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return headers

    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        cfg = self.config
        since = (now - timedelta(days=cfg["created_within_days"])).date().isoformat()
        by_id: dict[str, Item] = {}
        errors: list[str] = []

        for i, topic in enumerate(cfg["topics"]):
            if i:
                self.sleep(cfg.get("delay_between_requests_s", 2))
            params = {
                "q": f"topic:{topic} created:>={since} stars:>={cfg['min_stars']}",
                "sort": "stars",
                "order": "desc",
                "per_page": cfg["per_page"],
            }
            try:
                resp = http.get(
                    client,
                    SEARCH,
                    params=params,
                    headers=self._headers(),
                    retries=self.retries,
                    sleep=self.sleep,
                )
                repos = resp.json()["items"]
            except (http.FetchError, ValueError, KeyError) as exc:
                errors.append(f"{topic}: {exc}")
                continue
            for repo in repos:
                item = self._to_item(repo)
                if item.id in by_id:
                    # Cùng repo xuất hiện ở nhiều topic: gộp tag.
                    merged = list(dict.fromkeys(by_id[item.id].tags + item.tags))[:8]
                    by_id[item.id].tags = merged
                else:
                    by_id[item.id] = item

        if not by_id and errors:
            raise http.FetchError("; ".join(errors))
        return list(by_id.values())

    def _to_item(self, repo: dict) -> Item:
        tags = [t.lower() for t in repo.get("topics") or []]
        if repo.get("language"):
            tags.append(repo["language"].lower())
        url = repo["html_url"]
        return Item(
            id=make_id(url),
            title=repo["full_name"],
            url=url,
            source=self.name,
            category=self.config["category"],
            published_at=parse_iso(repo["created_at"]),
            metrics={"stars": int(repo["stargazers_count"])},
            tags=list(dict.fromkeys(tags))[:8],
            summary=short_summary(repo.get("description")),
        )
