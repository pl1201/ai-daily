"""HTTP client dùng chung.

User-Agent ghi tên dự án, retry có backoff + jitter, tôn trọng Retry-After.
"""

from __future__ import annotations

import random
import ssl
import time
from collections.abc import Callable

import httpx
import truststore

RETRY_STATUS = {429, 500, 502, 503, 504}
MAX_RETRY_AFTER_S = 60.0


class FetchError(Exception):
    """Không lấy được dữ liệu sau khi đã retry."""


def make_client(
    user_agent: str, timeout_s: float = 20, transport: httpx.BaseTransport | None = None
):
    # Dùng kho chứng chỉ của hệ điều hành (như trình duyệt, curl). Vẫn xác thực đầy đủ.
    ssl_context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    return httpx.Client(
        verify=ssl_context,
        headers={
            "User-Agent": user_agent,
            "Accept": "application/json, application/xml;q=0.9, */*;q=0.5",
        },
        timeout=timeout_s,
        follow_redirects=True,
        transport=transport,
    )


def _retry_after(resp: httpx.Response) -> float | None:
    raw = resp.headers.get("retry-after")
    if raw is None:
        return None
    try:
        return min(float(raw), MAX_RETRY_AFTER_S)
    except ValueError:
        return None


def get(
    client: httpx.Client,
    url: str,
    *,
    params: dict | None = None,
    headers: dict | None = None,
    retries: int = 3,
    base_delay_s: float = 1.0,
    sleep: Callable[[float], None] = time.sleep,
    rng: random.Random | None = None,
) -> httpx.Response:
    """GET với retry cho 429/5xx/timeout. 4xx khác lỗi ngay (không retry vô ích)."""
    rng = rng or random.Random()
    last = "chưa gọi"
    for attempt in range(retries + 1):
        wait: float | None = None
        try:
            resp = client.get(url, params=params, headers=headers)
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            last = f"{type(exc).__name__}: {exc}"
            if "CERTIFICATE_VERIFY_FAILED" in str(exc):
                # Lỗi cấu hình máy, thử lại bao nhiêu lần cũng không hết.
                raise FetchError(f"{url}: {last}") from exc
        else:
            if resp.status_code < 400:
                return resp
            last = f"HTTP {resp.status_code}"
            # GitHub trả 403 kèm Retry-After khi dính secondary rate limit.
            retryable = resp.status_code in RETRY_STATUS or (
                resp.status_code == 403 and "retry-after" in resp.headers
            )
            if not retryable:
                raise FetchError(f"{url}: {last}")
            wait = _retry_after(resp)
        if attempt == retries:
            break
        if wait is None:
            wait = base_delay_s * (2**attempt) * (0.5 + rng.random())  # backoff mũ + jitter
        sleep(wait)
    raise FetchError(f"{url}: {last} sau {retries + 1} lần thử")
