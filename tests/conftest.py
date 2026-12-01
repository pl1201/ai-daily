from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
import yaml

from crawler.pipeline.rank import load_interests
from tests.routing import fixture_json, make_handler  # noqa: F401  (re-export cho test)

ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 1, 23, 7, tzinfo=UTC)  # 06:07 ngày 2026-12-02 giờ VN


@pytest.fixture
def config() -> dict:
    return yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))


@pytest.fixture
def interests():
    return load_interests(ROOT / "config" / "interests.yaml")


class SleepRecorder(list):
    """Thay time.sleep: ghi lại các lần "ngủ" và không chờ thật."""

    def __call__(self, seconds: float) -> None:
        self.append(seconds)


@pytest.fixture
def no_sleep() -> SleepRecorder:
    return SleepRecorder()


def make_mock_client(handler) -> httpx.Client:
    """Client không đi ra mạng: mọi request vào `handler(request) -> Response`."""
    return httpx.Client(transport=httpx.MockTransport(handler), headers={"User-Agent": "test"})


def routing_handler(*, hn: bool = True, gh: bool = True):
    """Tương thích ngược với test cũ: tắt hn/gh bằng cách trả 500."""
    fail = set()
    if not hn:
        fail.add("hn.algolia.com")
    if not gh:
        fail.add("api.github.com")
    return make_handler(fail=fail)
