"""Mô phỏng cho bài `max-hai-bien-chuan`: max của hai biến chuẩn tắc."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    z = rng.standard_normal((n, 2))
    return _mean(z.max(axis=1))
