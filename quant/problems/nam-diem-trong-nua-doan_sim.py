"""Mô phỏng cho bài `nam-diem-trong-nua-doan`: độ rộng mẫu của 5 điểm đều."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    x = rng.random((n, 5))
    return _prob(x.max(axis=1) - x.min(axis=1) <= 0.5)
