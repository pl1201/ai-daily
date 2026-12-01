from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
import yaml

FIXTURES = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 1, 23, 7, tzinfo=UTC)  # 06:07 ngày 2026-12-02 giờ VN


def fixture_json(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def config() -> dict:
    return yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))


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
    def handler(request: httpx.Request) -> httpx.Response:
        host = request.url.host
        if host == "hn.algolia.com":
            return (
                httpx.Response(200, json=fixture_json("hn_algolia.json"))
                if hn
                else httpx.Response(500)
            )
        if host == "api.github.com":
            return (
                httpx.Response(200, json=fixture_json("github_search.json"))
                if gh
                else httpx.Response(500)
            )
        return httpx.Response(404)

    return handler
