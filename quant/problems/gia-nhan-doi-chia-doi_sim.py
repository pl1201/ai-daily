"""Mô phỏng cho bài `gia-nhan-doi-chia-doi`: mô phỏng giá nhân đôi hoặc giảm nửa."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    level = np.zeros(n, dtype=int)  # log2(giá/100)
    active = np.arange(n)
    while active.size:
        level[active] += np.where(rng.random(active.size) < 1 / 3, 1, -1)
        active = active[np.abs(level[active]) < 2]
    return _prob(level == 2)
