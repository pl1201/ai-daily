"""Mô phỏng cho bài `cuc-dai-dia-phuong`: đếm đỉnh cục bộ."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    x = rng.random((n, 25))
    peaks = ((x[:, 1:-1] > x[:, :-2]) & (x[:, 1:-1] > x[:, 2:])).sum(axis=1)
    return _mean(peaks.astype(float))
