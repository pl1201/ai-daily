"""Mô phỏng cho bài `ky-luc-moi-muoi-lam`: đếm đỉnh mới trong chuỗi giá độc lập."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    x = rng.random((n, 15))
    running_max = np.maximum.accumulate(x, axis=1)
    records = np.ones(n)
    records += (x[:, 1:] >= running_max[:, 1:]).sum(axis=1)
    return _mean(records)
