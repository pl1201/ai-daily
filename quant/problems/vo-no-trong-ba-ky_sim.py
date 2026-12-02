"""Mô phỏng cho bài `vo-no-trong-ba-ky`: mô phỏng chuyển hạng tín dụng 3 kỳ."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    state = np.zeros(n, dtype=int)  # 0 = A, 1 = B, 2 = D
    for _ in range(3):
        u = rng.random(n)
        from_a = np.where(u < 0.90, 0, np.where(u < 0.98, 1, 2))
        from_b = np.where(u < 0.10, 0, np.where(u < 0.90, 1, 2))
        state = np.where(state == 0, from_a, np.where(state == 1, from_b, 2))
    return _prob(state == 2)
