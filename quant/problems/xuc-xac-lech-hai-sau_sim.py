"""Mô phỏng cho bài `xuc-xac-lech-hai-sau`: rút xúc xắc và tung hai lần."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    loaded = rng.random(n) < 0.5
    p6 = np.where(loaded, 0.5, 1 / 6)
    two_sixes = (rng.random(n) < p6) & (rng.random(n) < p6)
    return _prob(loaded[two_sixes])
