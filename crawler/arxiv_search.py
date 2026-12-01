"""Tìm paper mới nhất theo chủ đề để chọn "Đọc thêm": `make papers Q="speculative decoding"`.

Dùng cho lesson-writer. Một request mỗi lần chạy (luật arXiv: <= 1 request / 3 giây).
In: ngày v1, ID, tiêu đề. Phải ĐỌC abstract thật trước khi trích dẫn; không suy từ tiêu đề.
"""

from __future__ import annotations

import re
import sys

import yaml

from crawler import http
from crawler.adapters import feed
from crawler.adapters.arxiv import API, abs_url
from crawler.util import setup_console
from crawler.verify_sources import ROOT


def query_to_arxiv(query: str) -> str:
    """'speculative decoding' -> all:speculative AND all:decoding; '"kv cache"' giữ nguyên cụm."""
    parts = re.findall(r'"[^"]+"|\S+', query)
    return " AND ".join(f"all:{p}" for p in parts)


def search(query: str, n: int = 10, *, abstracts: bool = False) -> int:
    config = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))
    with http.make_client(config["user_agent"], 25) as client:
        resp = http.get(
            client,
            API,
            params={
                # Không dấu ngoặc kép: AND theo từng từ. Có ngoặc kép: khớp cả cụm.
                "search_query": query_to_arxiv(query),
                "sortBy": "submittedDate",
                "sortOrder": "descending",
                "max_results": n,
            },
        )
    entries = feed.parse(resp.content).entries
    for e in entries:
        published = feed.entry_datetime(e, None)  # type: ignore[arg-type]
        print(
            f"{published.date()}  {abs_url(e.id).rsplit('/', 1)[-1]:<12} {feed.clean_title(e.title)}"
        )
        if abstracts:
            print("    " + " ".join(feed.entry_summary(e).split()))
    return 0 if entries else 1


if __name__ == "__main__":
    setup_console()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print('usage: python -m crawler.arxiv_search "query" [--abstracts]', file=sys.stderr)
        sys.exit(2)
    sys.exit(search(args[0], abstracts="--abstracts" in sys.argv))
