"""Mô phỏng cho bài `hai-so-lech-duoi-hai-phan-muoi`: hai số đều trên [0,1]."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    x = rng.random(n)
    y = rng.random(n)
    return _prob(np.abs(x - y) < 0.2)
