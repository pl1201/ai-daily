"""Mô phỏng cho bài `tro-ve-goc-sau-muoi-buoc`: vị trí sau 10 bước."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    steps = rng.integers(0, 2, (n, 10)) * 2 - 1
    return _prob(steps.sum(axis=1) == 0)
