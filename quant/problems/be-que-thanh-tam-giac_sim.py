"""Mô phỏng cho bài `be-que-thanh-tam-giac`: bẻ que tại hai điểm ngẫu nhiên."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    cuts = np.sort(rng.random((n, 2)), axis=1)
    pieces = np.stack([cuts[:, 0], cuts[:, 1] - cuts[:, 0], 1 - cuts[:, 1]], axis=1)
    return _prob((pieces < 0.5).all(axis=1))
