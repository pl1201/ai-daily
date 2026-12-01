"""Sinh dữ liệu mẫu offline vào tests/sample-data từ fixture (không cần mạng): `make sample`.

Tạo 2 ngày liên tiếp để giao diện có cả mục "sao tăng nhanh".
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import yaml

from crawler import storage
from crawler.runner import build_adapters, run

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"
OUT = ROOT / "tests" / "sample-data"
FIRST_RUN = datetime(2026, 12, 1, 23, 7, tzinfo=UTC)  # = 06:07 ngày 2026-12-02 giờ VN


def _handler(extra_stars: int):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "hn.algolia.com":
            return httpx.Response(
                200, json=json.loads((FIXTURES / "hn_algolia.json").read_text("utf-8"))
            )
        data = json.loads((FIXTURES / "github_search.json").read_text("utf-8"))
        for repo in data["items"]:
            repo["stargazers_count"] += extra_stars
        return httpx.Response(200, json=data)

    return handler


def main() -> None:
    config = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    for offset, extra in ((0, 0), (1, 37)):
        client = httpx.Client(transport=httpx.MockTransport(_handler(extra)))
        adapters = build_adapters(config, sleep=lambda _s: None)
        day = run(
            config,
            client,
            OUT,
            adapters=adapters,
            now=FIRST_RUN + timedelta(days=offset),
            trigger="local",
        )
        print("wrote", storage.write_day(OUT, day))


if __name__ == "__main__":
    main()
