"""Khử trùng lặp: URL đã chuẩn hóa, rồi tiêu đề gần giống.

Khi hai item trùng, giữ item của nguồn có dữ liệu giàu hơn, ghi nguồn còn lại vào `also_on`
và giữ số liệu của nguồn bị gộp (tiền tố `<nguồn>_`). Ví dụ: bài HN trỏ tới repo GitHub thì giữ item
GitHub (có sao, topic) kèm `hackernews_points`; paper có trên arXiv và HF Daily Papers thì giữ bản HF (có upvote).
"""

from __future__ import annotations

import re

from crawler.models import Item
from crawler.util import normalize_url

# Số nhỏ hơn = được giữ khi trùng.
PREFERENCE = {"github": 0, "hf_papers": 0, "arxiv": 1}
TITLE_JACCARD = 0.85
MIN_TITLE_TOKENS = 4  # tiêu đề quá ngắn ("Show HN") không đủ để kết luận là trùng

_NON_WORD = re.compile(r"[^\w]+", re.UNICODE)
_NOISE_PREFIX = re.compile(r"^(show hn|ask hn|tell hn|launch hn)\s*:\s*", re.I)


def title_tokens(title: str) -> frozenset[str]:
    return frozenset(t for t in _NON_WORD.split(_NOISE_PREFIX.sub("", title.lower())) if t)


def similar_titles(a: frozenset[str], b: frozenset[str]) -> bool:
    if min(len(a), len(b)) < MIN_TITLE_TOKENS:
        return False
    return len(a & b) / len(a | b) >= TITLE_JACCARD


def _pref(item: Item) -> int:
    return PREFERENCE.get(item.source, 5)


def _merge(a: Item, b: Item) -> Item:
    winner, loser = (b, a) if _pref(b) < _pref(a) else (a, b)
    winner.also_on = sorted(
        (set(winner.also_on) | set(loser.also_on) | {loser.source}) - {winner.source}
    )
    for name, value in loser.metrics.items():
        winner.metrics.setdefault(f"{loser.source}_{name}", value)
    winner.tags = list(dict.fromkeys(winner.tags + loser.tags))[:8]
    if not winner.summary:
        winner.summary = loser.summary
    return winner


def dedupe(items: list[Item]) -> list[Item]:
    kept: list[Item] = []
    keys: list[str] = []
    tokens: list[frozenset[str]] = []

    for item in items:
        key, toks = normalize_url(item.url), title_tokens(item.title)
        hit = next(
            (
                i
                for i in range(len(kept))
                if keys[i] == key
                or (kept[i].category == item.category and similar_titles(tokens[i], toks))
            ),
            None,
        )
        if hit is None:
            kept.append(item)
            keys.append(key)
            tokens.append(toks)
            continue
        kept[hit] = _merge(kept[hit], item)
        keys[hit], tokens[hit] = normalize_url(kept[hit].url), title_tokens(kept[hit].title)
    return kept
