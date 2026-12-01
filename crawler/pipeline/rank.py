"""Xếp hạng tối giản của Giai đoạn 1.

Điểm = 100 * log1p(chỉ số chính) / log1p(chỉ số chính lớn nhất cùng nguồn).
Chỉ số chính: points (HN), stars (GitHub). Giai đoạn 2 thay bằng công thức đầy đủ
(độ mới + từ khóa sở thích) và ghi vào docs/ranking.md.
"""

from __future__ import annotations

import math
from collections import defaultdict

from crawler.models import SECTION_OF_CATEGORY, Item, Sections

PRIMARY_METRIC = {"hackernews": "points", "github": "stars"}


def _primary(item: Item) -> float:
    return float(item.metrics.get(PRIMARY_METRIC.get(item.source, "points"), 0))


def rank(items: list[Item], max_per_section: int) -> Sections:
    best: dict[str, float] = defaultdict(float)
    for item in items:
        best[item.source] = max(best[item.source], _primary(item))

    for item in items:
        top = best[item.source]
        item.score = round(100 * math.log1p(_primary(item)) / math.log1p(top), 1) if top else 0.0

    sections: dict[str, list[Item]] = {"dev_news": [], "ai_news": [], "repos": [], "papers": []}
    for item in sorted(items, key=lambda i: (-i.score, -i.published_at.timestamp(), i.title)):
        bucket = sections[SECTION_OF_CATEGORY[item.category]]
        if len(bucket) < max_per_section:
            bucket.append(item)
    return Sections(**sections)
