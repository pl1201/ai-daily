"""Mô phỏng cho bài `hai-chi-bao-doc-lap`: hai chỉ báo độc lập có điều kiện."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    event = rng.random(n) < 0.1
    p_fire = np.where(event, 0.7, 0.2)
    both = (rng.random(n) < p_fire) & (rng.random(n) < p_fire)
    return _prob(event[both])
