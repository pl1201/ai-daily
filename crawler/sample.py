"""Sinh dữ liệu mẫu offline vào tests/sample-data từ fixture (không cần mạng): `make sample`.

Tạo 2 ngày liên tiếp để giao diện có cả mục "sao tăng nhanh".
"""

from __future__ import annotations

import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import yaml

from crawler import storage
from crawler.pipeline.rank import load_interests
from crawler.runner import build_adapters, load_content, run
from tests.routing import ROUTES, make_handler

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tests" / "sample-data"
FIRST_RUN = datetime(2026, 12, 1, 23, 7, tzinfo=UTC)  # = 06:07 ngày 2026-12-02 giờ VN


def main() -> None:
    config = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))
    interests = load_interests(ROOT / "config" / "interests.yaml")
    if OUT.exists():
        shutil.rmtree(OUT)
    # Ngày 1: chỉ GitHub trả dữ liệu (các nguồn khác "lỗi"), nên /status có ví dụ nguồn lỗi và ngày 2
    # vẫn còn đủ tin chưa lặp lại. Ngày 2: mọi nguồn OK, sao của repo tăng để có mục "sao tăng nhanh".
    only_github = {key.split("/")[0] for key in ROUTES if not key.startswith("api.github.com")}
    for offset, extra, fail in ((0, 0, only_github), (1, 37, set())):
        client = httpx.Client(
            transport=httpx.MockTransport(make_handler(extra_stars=extra, fail=fail))
        )
        adapters = build_adapters(config, sleep=lambda _s: None)
        day = run(
            config,
            client,
            OUT,
            interests,
            content=load_content(),
            adapters=adapters,
            now=FIRST_RUN + timedelta(days=offset),
            trigger="local",
        )
        print("wrote", storage.write_day(OUT, day))


if __name__ == "__main__":
    main()
