import random

import httpx
import pytest

from crawler import http
from tests.conftest import make_mock_client


def test_retries_5xx_then_succeeds(no_sleep):
    seq = iter([503, 502, 200])
    client = make_mock_client(lambda r: httpx.Response(next(seq), json={"ok": True}))
    resp = http.get(client, "https://x.test/", retries=3, sleep=no_sleep, rng=random.Random(1))
    assert resp.json() == {"ok": True}
    assert len(no_sleep) == 2  # ngủ giữa các lần thử


def test_backoff_grows_exponentially(no_sleep):
    client = make_mock_client(lambda r: httpx.Response(500))
    with pytest.raises(http.FetchError):
        http.get(client, "https://x.test/", retries=3, sleep=no_sleep, rng=random.Random(0))
    assert len(no_sleep) == 3
    # độ trễ gốc 1, 2, 4 giây, nhân jitter 0.5..1.5
    for i, waited in enumerate(no_sleep):
        assert 0.5 * 2**i <= waited <= 1.5 * 2**i


def test_respects_retry_after(no_sleep):
    seq = iter([429, 200])
    client = make_mock_client(
        lambda r: httpx.Response(next(seq), headers={"retry-after": "7"}, json={})
    )
    http.get(client, "https://x.test/", sleep=no_sleep)
    assert no_sleep == [7.0]


def test_retry_after_is_capped(no_sleep):
    seq = iter([429, 200])
    client = make_mock_client(
        lambda r: httpx.Response(next(seq), headers={"retry-after": "99999"}, json={})
    )
    http.get(client, "https://x.test/", sleep=no_sleep)
    assert no_sleep == [http.MAX_RETRY_AFTER_S]


def test_404_does_not_retry(no_sleep):
    calls = []
    client = make_mock_client(lambda r: calls.append(1) or httpx.Response(404))
    with pytest.raises(http.FetchError, match="404"):
        http.get(client, "https://x.test/", sleep=no_sleep)
    assert len(calls) == 1 and not no_sleep


def test_timeout_is_retried(no_sleep):
    seq = iter(["timeout", "ok"])

    def handler(request):
        if next(seq) == "timeout":
            raise httpx.ReadTimeout("slow", request=request)
        return httpx.Response(200, json={})

    http.get(make_mock_client(handler), "https://x.test/", sleep=no_sleep)
    assert len(no_sleep) == 1
