"""Hàm tiện ích chuẩn hóa: URL, id, tóm tắt, ngày giờ."""

from __future__ import annotations

import hashlib
import re
import sys
from datetime import UTC, datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

VN_TZ = timezone(timedelta(hours=7))
_TRACKING = re.compile(r"^(utm_|ref$|ref_src$|fbclid$|gclid$|mc_)", re.I)


def normalize_url(url: str) -> str:
    """Bỏ utm_*, fragment, 'www.', dấu '/' thừa; hạ chữ thường scheme và host."""
    parts = urlsplit(url.strip())
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query) if not _TRACKING.match(k)])
    path = parts.path.rstrip("/") or ""
    return urlunsplit((parts.scheme.lower(), host, path, query, ""))


def make_id(url: str) -> str:
    return hashlib.sha1(normalize_url(url).encode()).hexdigest()[:12]


_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def short_summary(text: str | None, max_sentences: int = 2, max_chars: int = 300) -> str:
    """Tối đa 2 câu và 300 ký tự, bỏ thẻ HTML đơn giản. Không bao giờ tải toàn văn."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    out = " ".join(_SENTENCE_END.split(text)[:max_sentences])
    if len(out) > max_chars:
        out = out[: max_chars - 1].rstrip() + "…"
    return out


def clean_text(text: str | None, max_chars: int = 5000) -> str:
    """Toàn văn ngắn (ví dụ abstract): bỏ thẻ HTML đơn giản, gộp khoảng trắng, giới hạn độ dài."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()[:max_chars]


def setup_console() -> None:
    """Console Windows mặc định cp1252 không in được tiếng Việt: ép stdout/stderr sang UTF-8."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def utc_now() -> datetime:
    return datetime.now(UTC)


def vn_date(moment: datetime):
    return moment.astimezone(VN_TZ).date()


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)
