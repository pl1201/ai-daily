"""Mô phỏng cho bài `trung-vi-ba-lenh`: trung vị của 3 số đều."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    med = np.median(rng.random((n, 3)), axis=1)
    return _prob(med < 0.25)
