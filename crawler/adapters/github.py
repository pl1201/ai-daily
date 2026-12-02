"""GitHub Search API: repo tạo trong N ngày gần nhất, theo topic, sắp theo sao.

Giới hạn (docs/sources.md): 30 request/phút có token, tối đa 1.000 kết quả/truy vấn.
Ta gọi mỗi topic một request, cách nhau `delay_between_requests_s`.
"""

from __future__ import annotations

import logging
import os
import re
from datetime import datetime, timedelta

import httpx

from crawler import http
from crawler.adapters.base import Adapter
from crawler.models import Item
from crawler.util import make_id, parse_iso, short_summary

log = logging.getLogger("crawler.github")

SEARCH = "https://api.github.com/search/repositories"

# Từ hay gặp trong repo phát tán "bản crack"/mã độc hoặc bơm sao.
_SPAM_WORDS = re.compile(
    r"\b(windows|download|crack(ed)?|activator|keygen|serial|free|installer|setup)\b", re.I
)


def suspicion(repo: dict) -> tuple[int, list[str]]:
    """Điểm nghi ngờ repo rác/bơm sao (mỗi dấu hiệu 1 điểm). Chỉ dùng dữ liệu có sẵn trong kết quả search.

    Từng dấu hiệu riêng lẻ có thể là repo thật (ví dụ list tài nguyên nhỏ), nên chỉ loại khi
    cộng đủ `spam_threshold` điểm. Ngưỡng và lý do: docs/ranking.md.
    """
    stars = int(repo.get("stargazers_count") or 0)
    forks = int(repo.get("forks_count") or 0)
    issues = int(repo.get("open_issues_count") or 0)
    size_kb = int(repo.get("size") or 0)
    text = f"{repo.get('name', '')} {repo.get('description') or ''}"
    reasons: list[str] = []

    if stars >= 100 and size_kb <= 30 and issues == 0:
        reasons.append("nhiều sao nhưng gần như không có mã và không có issue")
    if stars >= 100 and forks / stars < 0.05:
        reasons.append("tỉ lệ fork/sao rất thấp")
    words = re.findall(r"\w+", (repo.get("description") or "").lower())
    if len(words) >= 6 and len(set(words)) / len(words) < 0.5:
        reasons.append("mô tả lặp từ")
    if _SPAM_WORDS.search(text) and stars >= 100:
        reasons.append("tên/mô tả có từ khóa kiểu bản crack, download")
    return len(reasons), reasons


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
                points, reasons = suspicion(repo)
                if points >= cfg.get("spam_threshold", 2):
                    log.info("loại repo nghi rác %s: %s", repo.get("full_name"), "; ".join(reasons))
                    continue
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
            metrics={
                "stars": int(repo["stargazers_count"]),
                "forks": int(repo.get("forks_count") or 0),
            },
            tags=list(dict.fromkeys(tags))[:8],
            summary=short_summary(repo.get("description")),
        )


class GitHubQuant(GitHubRepos):
    """Repo mới theo topic quant (config `github_quant`); cùng luật và bộ lọc rác với `GitHubRepos`."""

    name = "github_quant"
