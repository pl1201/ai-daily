"""Mô phỏng cho bài `ve-goc-tren-luoi-hai-chieu`: bước đi 4 bước trên lưới."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    moves = np.array([[1, 0], [-1, 0], [0, 1], [0, -1]])
    idx = rng.integers(0, 4, (n, 4))
    end = moves[idx].sum(axis=1)
    return _prob((end == 0).all(axis=1))
