"""Mô phỏng cho bài `hai-nguoi-hen-gap`: hai thời điểm đến độc lập."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    x = rng.random(n) * 60
    y = rng.random(n) * 60
    return _prob(np.abs(x - y) <= 15)
