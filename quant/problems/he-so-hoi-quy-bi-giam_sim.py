"""Mô phỏng cho bài `he-so-hoi-quy-bi-giam`: hồi quy OLS lặp 20.000 lần trên tín hiệu có nhiễu."""

import numpy as np

N = 20000


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    x = rng.standard_normal((n, 200))
    observed = x + rng.standard_normal((n, 200))
    y = 2 * x + rng.standard_normal((n, 200))
    xc = observed - observed.mean(axis=1, keepdims=True)
    yc = y - y.mean(axis=1, keepdims=True)
    slope = (xc * yc).sum(axis=1) / (xc * xc).sum(axis=1)
    return _mean(slope)
