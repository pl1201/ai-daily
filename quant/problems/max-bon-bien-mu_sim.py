"""Mô phỏng cho bài `max-bon-bien-mu`: max của 4 biến mũ."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    x = rng.exponential(1.0, (n, 4))
    return _mean(x.max(axis=1))
