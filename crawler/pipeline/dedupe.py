"""Khử trùng lặp theo URL đã chuẩn hóa. (Giai đoạn 2 thêm tiêu đề gần giống.)

Bài HN trỏ tới repo GitHub thì gộp làm một: giữ item của GitHub (có sao, topic),
ghi `also_on` và cộng số điểm/bình luận HN vào `metrics`.
"""

from __future__ import annotations

from crawler.models import Item
from crawler.util import normalize_url

# Nguồn có dữ liệu giàu hơn thì được giữ khi trùng.
PREFERENCE = {"github": 0, "arxiv": 0, "hf_papers": 1}


def _rank_key(item: Item) -> int:
    return PREFERENCE.get(item.source, 5)


def dedupe(items: list[Item]) -> list[Item]:
    kept: dict[str, Item] = {}
    for item in items:
        key = normalize_url(item.url)
        current = kept.get(key)
        if current is None:
            kept[key] = item
            continue
        winner, loser = (item, current) if _rank_key(item) < _rank_key(current) else (current, item)
        winner.also_on = sorted(set(winner.also_on + loser.also_on + [loser.source]))
        for name, value in loser.metrics.items():
            winner.metrics.setdefault(f"{loser.source}_{name}", value)
        winner.tags = list(dict.fromkeys(winner.tags + loser.tags))[:8]
        kept[key] = winner
    return list(kept.values())
