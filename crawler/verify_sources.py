"""Kiểm chứng `sources` của bài học và thuật ngữ: `make verify-sources`.

1. Link: GET từng URL. 404/410/lỗi DNS = LỖI (link chết). 401/403/429/5xx/timeout = CẢNH BÁO
   (nhiều site chặn bot nhưng người đọc vẫn mở được).
2. arXiv: đối chiếu ID với API chính thức, một request cho tất cả ID (luật arXiv: <= 1 request / 3 giây):
   ID phải tồn tại, tiêu đề phải giống và ngày `published` phải khớp ngày v1.
   Đây là lưới chặn việc nhớ nhầm hoặc bịa paper.
"""

from __future__ import annotations

import re
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import httpx
import yaml

from crawler import http
from crawler.adapters import feed
from crawler.lessons import LintError, Source, load_all
from crawler.pipeline.dedupe import similar_titles, title_tokens
from crawler.util import setup_console

ROOT = Path(__file__).resolve().parent.parent
ARXIV_API = "https://export.arxiv.org/api/query"
_ARXIV_ID = re.compile(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})")
# ADR-0006: dự án không kết nối tới WorldQuant BRAIN, kể cả để kiểm link. Người dùng tự kiểm link này.
SKIP_HOSTS = ("worldquant.com", "worldquantbrain.com")
TITLE_SIMILARITY = 0.6
BATCH = 50


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checked_links: int = 0
    checked_papers: int = 0


def is_skipped(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == h or host.endswith("." + h) for h in SKIP_HOSTS)


def arxiv_id(url: str) -> str | None:
    m = _ARXIV_ID.search(url)
    return m.group(1) if m else None


def _jaccard(a: str, b: str) -> float:
    ta, tb = title_tokens(a), title_tokens(b)
    return len(ta & tb) / len(ta | tb) if ta | tb else 0.0


def check_arxiv(
    sources: dict[str, list[Source]],
    client: httpx.Client,
    *,
    sleep: Callable[[float], None] = time.sleep,
) -> tuple[list[str], int]:
    """`sources`: {nơi dùng: [Source]}. Trả (lỗi, số paper đã kiểm)."""
    wanted: dict[str, list[tuple[str, Source]]] = {}
    for where, srcs in sources.items():
        for s in srcs:
            if (pid := arxiv_id(s.url)) and s.kind == "paper":
                wanted.setdefault(pid, []).append((where, s))
    ids = sorted(wanted)
    errors: list[str] = []
    for start in range(0, len(ids), BATCH):
        chunk = ids[start : start + BATCH]
        if start:
            sleep(3.5)
        resp = http.get(
            client,
            ARXIV_API,
            params={"id_list": ",".join(chunk), "max_results": len(chunk)},
            retries=2,
        )
        found = {}
        for entry in feed.parse(resp.content).entries:
            raw_id = re.sub(r"v\d+$", "", (entry.get("id") or "").rsplit("/abs/", 1)[-1])
            found[raw_id] = entry
        for pid in chunk:
            entry = found.get(pid)
            for where, s in wanted[pid]:
                if entry is None:
                    errors.append(f"{where}: arXiv {pid} không tồn tại ('{s.title}')")
                    continue
                real = feed.clean_title(entry.get("title"))
                if not (
                    similar_titles(title_tokens(s.title), title_tokens(real))
                    or _jaccard(s.title, real) >= TITLE_SIMILARITY
                ):
                    errors.append(f"{where}: arXiv {pid} là '{real}', không phải '{s.title}'")
                published = feed.entry_datetime(entry, None)  # type: ignore[arg-type]
                if s.published and published and published.date() != s.published:
                    errors.append(
                        f"{where}: arXiv {pid} v1 đăng {published.date()}, front-matter ghi {s.published}"
                    )
    return errors, len(ids)


def check_links(
    urls: dict[str, list[str]],
    client: httpx.Client,
    *,
    sleep: Callable[[float], None] = time.sleep,
    delay_s: float = 0.5,
) -> tuple[list[str], list[str]]:
    """`urls`: {url: [nơi dùng]}. Trả (lỗi, cảnh báo)."""
    errors, warnings = [], []
    for url in [u for u in urls if is_skipped(u)]:
        warnings.append(f"{url}: không kiểm tự động theo ADR-0006 (WorldQuant); hãy tự mở link")
    urls = {u: w for u, w in urls.items() if not is_skipped(u)}
    for i, (url, where) in enumerate(sorted(urls.items())):
        if i:
            sleep(delay_s)
        try:
            resp = client.get(url)
        except httpx.HTTPError as exc:
            msg = f"{url} ({', '.join(where)}): {type(exc).__name__}"
            (
                errors if "name" in str(exc).lower() or "resolve" in str(exc).lower() else warnings
            ).append(msg)
            continue
        if resp.status_code in (404, 410):
            errors.append(f"{url} ({', '.join(where)}): HTTP {resp.status_code}")
        elif resp.status_code >= 400:
            warnings.append(
                f"{url} ({', '.join(where)}): HTTP {resp.status_code} (có thể chặn bot)"
            )
    return errors, warnings


def collect() -> tuple[dict[str, list[Source]], dict[str, list[str]]]:
    lessons, terms = load_all()
    per_place: dict[str, list[Source]] = {}
    for lesson in lessons:
        per_place[lesson.slug] = list(lesson.meta.sources)
    for term in terms:
        per_place[f"glossary/{term.slug}"] = list(term.meta.sources)
    # Gói đào sâu (ADR-0009): paper chính, paper liên quan và link mã nguồn đã ghim commit.
    from crawler.deepdives import load_all_deepdives

    for dive in load_all_deepdives():
        m = dive.meta
        per_place[f"deepdives/{dive.slug}"] = [
            Source(title=m.paper.title, url=m.paper.url, kind="paper", published=m.paper.published),
            *m.related,
            *[Source(title=c.title, url=c.url, kind="other") for c in m.code],
        ]
    urls: dict[str, list[str]] = {}
    for where, srcs in per_place.items():
        for s in srcs:
            urls.setdefault(s.url, []).append(where)
    return per_place, urls


def main() -> int:
    setup_console()
    config = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))
    try:
        per_place, urls = collect()
    except LintError as exc:
        print(f"Lint lỗi, sửa trước:\n{exc}", file=sys.stderr)
        return 2
    report = Report(checked_links=len(urls))
    with http.make_client(config["user_agent"], 25) as client:
        try:
            errs, report.checked_papers = check_arxiv(per_place, client)
            report.errors += errs
        except http.FetchError as exc:
            # API arXiv đôi khi chặn tạm thời (403/429): không được coi là link chết hay lỗi bài học.
            report.warnings.append(
                f"KHÔNG kiểm chứng được paper arXiv lúc này ({exc}); thử lại sau"
            )
        errs, warns = check_links(urls, client)
        report.errors += errs
        report.warnings += warns
    print(f"Đã kiểm {report.checked_links} link, {report.checked_papers} paper arXiv.")
    for w in report.warnings:
        print(f"CẢNH BÁO  {w}")
    for e in report.errors:
        print(f"LỖI       {e}", file=sys.stderr)
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())


__all__ = ["Report", "arxiv_id", "check_arxiv", "check_links", "collect", "date"]
