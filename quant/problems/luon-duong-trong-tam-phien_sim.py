"""Mô phỏng cho bài `luon-duong-trong-tam-phien`: bước đi đối xứng 8 bước luôn dương."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    steps = rng.integers(0, 2, (n, 8)) * 2 - 1
    path = steps.cumsum(axis=1)
    return _prob((path > 0).all(axis=1))
