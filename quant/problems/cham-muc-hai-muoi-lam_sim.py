"""Mô phỏng cho bài `cham-muc-hai-muoi-lam`: mô phỏng từng ván tới khi chạm 0 hoặc 25."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    pos = np.full(n, 10)
    active = np.arange(n)
    while active.size:
        pos[active] += rng.integers(0, 2, active.size) * 2 - 1
        active = active[(pos[active] > 0) & (pos[active] < 25)]
    return _prob(pos == 25)
