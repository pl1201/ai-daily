"""Mô phỏng cho bài `pha-san-co-thien-lech`: mô phỏng từng ván cho tới khi chạm 0 hoặc 10."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    pos = np.full(n, 5)
    active = np.arange(n)
    while active.size:
        step = np.where(rng.random(active.size) < 0.45, 1, -1)
        pos[active] += step
        active = active[(pos[active] > 0) & (pos[active] < 10)]
    return _prob(pos == 10)
