"""Mô phỏng cho bài `cham-moc-ba-trong-sau-buoc`: giá trị lớn nhất của bước đi 6 bước."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    steps = rng.integers(0, 2, (n, 6)) * 2 - 1
    return _prob(steps.cumsum(axis=1).max(axis=1) >= 3)
