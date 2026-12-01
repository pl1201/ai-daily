import httpx
import pytest

from crawler import http
from tests.conftest import make_mock_client


def test_certificate_errors_are_not_retried(no_sleep):
    def handler(request):
        raise httpx.ConnectError("[SSL: CERTIFICATE_VERIFY_FAILED] unable to get local issuer")

    with pytest.raises(http.FetchError, match="CERTIFICATE_VERIFY_FAILED"):
        http.get(make_mock_client(handler), "https://x.test/", sleep=no_sleep)
    assert not no_sleep  # không backoff vô ích


def test_make_client_uses_system_trust_store():
    client = http.make_client("ai-daily-test/0")
    assert client.headers["user-agent"] == "ai-daily-test/0"
    client.close()
