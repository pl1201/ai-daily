"""Mô phỏng cho bài `chon-quy-hai-quy-thang`: chọn quỹ ngẫu nhiên và quan sát hai quý thắng."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    p = np.array([0.6, 0.5, 0.4])
    pick = rng.integers(0, 3, n)
    wins = (rng.random(n) < p[pick]) & (rng.random(n) < p[pick])
    return _prob(pick[wins] == 0)
