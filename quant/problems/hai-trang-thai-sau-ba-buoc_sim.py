"""Mô phỏng cho bài `hai-trang-thai-sau-ba-buoc`: chuỗi hai trạng thái sau 3 bước."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    state = np.zeros(n, dtype=int)
    for _ in range(3):
        u = rng.random(n)
        state = np.where(state == 0, (u < 0.2).astype(int), np.where(u < 0.3, 0, 1))
    return _prob(state == 0)
