"""Hàm dùng chung cho nguồn RSS/Atom (feedparser)."""

from __future__ import annotations

import calendar
import re
from datetime import UTC, datetime

import feedparser

from crawler.util import short_summary


def parse(content: bytes) -> feedparser.FeedParserDict:
    return feedparser.parse(content)


def entry_datetime(entry, fallback: datetime) -> datetime:
    """Ngày đăng của entry; thiếu thì dùng `fallback` (thời điểm gọi)."""
    for key in ("published_parsed", "updated_parsed"):
        parsed = entry.get(key)
        if parsed:
            return datetime.fromtimestamp(calendar.timegm(parsed), tz=UTC)
    return fallback


def entry_tags(entry, limit: int = 5) -> list[str]:
    tags = []
    for tag in entry.get("tags") or []:
        term = (tag.get("term") or "").strip().lower()
        if term:
            tags.append(re.sub(r"\s+", "-", term))
    return list(dict.fromkeys(tags))[:limit]


def entry_summary(entry) -> str:
    return short_summary(entry.get("summary") or entry.get("description"))


def clean_title(title: str | None) -> str:
    return re.sub(r"\s+", " ", title or "").strip()
