"""Mô phỏng cho bài `martingale-q-tren-p`: mô phỏng tới khi chạm +4 hoặc -4."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    pos = np.zeros(n, dtype=int)
    active = np.arange(n)
    while active.size:
        pos[active] += np.where(rng.random(active.size) < 0.6, 1, -1)
        active = active[np.abs(pos[active]) < 4]
    return _prob(pos == 4)
