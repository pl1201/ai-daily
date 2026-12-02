"""Mô phỏng cho bài `so-lan-ve-goc-trong-hai-muoi`: đếm số lần ở vị trí 0."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    steps = rng.integers(0, 2, (n, 20)) * 2 - 1
    visits = (steps.cumsum(axis=1) == 0).sum(axis=1)
    return _mean(visits.astype(float))
