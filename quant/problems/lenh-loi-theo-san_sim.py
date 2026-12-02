"""Mô phỏng cho bài `lenh-loi-theo-san`: chọn sàn và lỗi."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    venue = rng.choice(3, size=n, p=[0.5, 0.3, 0.2])
    fail = rng.random(n) < np.array([0.02, 0.05, 0.10])[venue]
    return _prob(venue[fail] == 2)
