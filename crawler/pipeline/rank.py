"""Xếp hạng theo sở thích. Công thức và ví dụ tính tay: docs/ranking.md.

    điểm = (w_src * s_src + w_fresh * s_fresh + w_kw * s_kw) * (penalty nếu không khớp từ khóa nào)

- s_src  : log1p(chỉ số chính) / log1p(chỉ số lớn nhất cùng nguồn) * 100;
           nguồn không có chỉ số (RSS, arXiv) lấy mức trung tính;
           cộng thưởng nếu nhiều nguồn cùng đăng.
- s_fresh: 100 * 0.5 ** (tuổi_giờ / half_life_giờ_của_mục)
- s_kw   : min(100, 100 * tổng_trọng_số_khớp / keyword_cap)
"""

from __future__ import annotations

import math
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import yaml

from crawler.models import SECTION_OF_CATEGORY, Item, Sections

# Thứ tự ưu tiên của "chỉ số chính" trong item.metrics.
PRIMARY_METRICS = ("points", "stars", "upvotes", "reactions")


@dataclass(frozen=True)
class Interests:
    keywords: list[tuple[re.Pattern[str], float]]
    weight_source: float
    weight_freshness: float
    weight_keyword: float
    keyword_cap: float
    offtopic_penalty: float
    neutral_source_score: float
    cross_source_bonus: float
    half_life_hours: dict[str, float]
    # Giới hạn số mục mỗi nguồn trong một mục (theo category), để một nguồn không chiếm hết chỗ.
    max_per_source: dict[str, int] = field(default_factory=dict)


def _compile(term: str) -> re.Pattern[str]:
    # \b không hợp với ký tự như "/" hoặc "." ở đầu/cuối, nên dùng lookaround theo chữ-số.
    return re.compile(rf"(?<![\w]){re.escape(term.lower())}(?![\w])", re.I)


def load_interests(path: Path) -> Interests:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    r = raw["ranking"]
    keywords = [
        (_compile(term), float(weight))
        for weight, terms in raw["keywords"].items()
        for term in terms
    ]
    return Interests(
        keywords=keywords,
        weight_source=r["weight_source"],
        weight_freshness=r["weight_freshness"],
        weight_keyword=r["weight_keyword"],
        keyword_cap=r["keyword_cap"],
        offtopic_penalty=r["offtopic_penalty"],
        neutral_source_score=r["neutral_source_score"],
        cross_source_bonus=r["cross_source_bonus"],
        half_life_hours=r["half_life_hours"],
        max_per_source={k: int(v) for k, v in r.get("max_per_source", {}).items()},
    )


def _primary(item: Item) -> float | None:
    for key in PRIMARY_METRICS:
        if key in item.metrics:
            return float(item.metrics[key])
    return None


def keyword_weight(item: Item, interests: Interests) -> float:
    """Tổng trọng số khớp: tiêu đề tính đủ, tag/tóm tắt tính nửa."""
    title = item.title
    rest = " ".join([*item.tags, item.summary])
    total = 0.0
    for pattern, weight in interests.keywords:
        if pattern.search(title):
            total += weight
        elif pattern.search(rest):
            total += weight / 2
    return total


def freshness(item: Item, now: datetime, half_life_hours: float) -> float:
    age_h = max(0.0, (now - item.published_at).total_seconds() / 3600)
    return 100 * 0.5 ** (age_h / half_life_hours)


def score_items(items: list[Item], interests: Interests, now: datetime) -> None:
    best: dict[str, float] = defaultdict(float)
    for item in items:
        p = _primary(item)
        if p is not None:
            best[item.source] = max(best[item.source], p)

    for item in items:
        p = _primary(item)
        if p is None or best[item.source] <= 0:
            s_src = interests.neutral_source_score
        else:
            s_src = 100 * math.log1p(p) / math.log1p(best[item.source])
        s_src = min(100.0, s_src + interests.cross_source_bonus * len(item.also_on))

        s_fresh = freshness(item, now, interests.half_life_hours[item.category])
        kw = keyword_weight(item, interests)
        s_kw = min(100.0, 100 * kw / interests.keyword_cap)

        score = (
            interests.weight_source * s_src
            + interests.weight_freshness * s_fresh
            + interests.weight_keyword * s_kw
        )
        if kw == 0:
            score *= interests.offtopic_penalty
        item.score = round(min(100.0, max(0.0, score)), 1)


def rank(items: list[Item], max_per_section: int, interests: Interests, now: datetime) -> Sections:
    score_items(items, interests, now)
    sections: dict[str, list[Item]] = {
        "dev_news": [],
        "ai_news": [],
        "repos": [],
        "papers": [],
        "quant": [],
    }
    per_source: dict[tuple[str, str], int] = defaultdict(int)
    for item in sorted(items, key=lambda i: (-i.score, -i.published_at.timestamp(), i.title)):
        bucket = sections[SECTION_OF_CATEGORY[item.category]]
        cap = interests.max_per_source.get(item.category)
        if cap is not None and per_source[(item.category, item.source)] >= cap:
            continue
        if len(bucket) < max_per_section:
            bucket.append(item)
            per_source[(item.category, item.source)] += 1
    return Sections(**sections)
