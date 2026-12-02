"""Mô phỏng cho bài `hai-muoi-chien-luoc-vo-gia-tri`: 20 kiểm định z độc lập dưới giả thuyết không."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    z = rng.standard_normal((n, 20))
    return _prob((np.abs(z) > 1.959963984540054).any(axis=1))
