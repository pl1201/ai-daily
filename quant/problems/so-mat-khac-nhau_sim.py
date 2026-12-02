"""Mô phỏng cho bài `so-mat-khac-nhau`: đếm số mặt xuất hiện."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    rolls = rng.integers(0, 10, (n, 15))
    distinct = np.zeros(n)
    for face in range(10):
        distinct += (rolls == face).any(axis=1)
    return _mean(distinct)
