"""Mô phỏng cho bài `it-nhat-mot-ngay-tang`: hai phiên độc lập, điều kiện ít nhất một phiên tăng."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    up = rng.random((n, 2)) < 0.55
    any_up = up.any(axis=1)
    return _prob(up[any_up].all(axis=1))
