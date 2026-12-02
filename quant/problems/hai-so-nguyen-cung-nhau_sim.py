"""Mô phỏng cho bài `hai-so-nguyen-cung-nhau`: hai số nguyên đều trong 1..30."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    a = rng.integers(1, 31, n)
    b = rng.integers(1, 31, n)
    return _prob(np.gcd(a, b) == 1)
