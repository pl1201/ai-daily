"""Mô phỏng cho bài `hht-truoc-thh`: so thời điểm xuất hiện HHT và THH."""

import numpy as np

N = 200000


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    flips = rng.integers(0, 2, (n, 150))
    a = (flips[:, :-2] == 1) & (flips[:, 1:-1] == 1) & (flips[:, 2:] == 0)  # HHT
    b = (flips[:, :-2] == 0) & (flips[:, 1:-1] == 1) & (flips[:, 2:] == 1)  # THH
    first_a = np.where(a.any(axis=1), a.argmax(axis=1), 10**6)
    first_b = np.where(b.any(axis=1), b.argmax(axis=1), 10**6)
    decided = (first_a < 10**6) | (first_b < 10**6)
    return _prob(first_a[decided] < first_b[decided])
