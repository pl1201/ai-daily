"""Mô phỏng cho bài `cap-trung-sinh-nhat`: đếm cặp trùng ngày sinh."""

import numpy as np

N = 200000


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    days = rng.integers(0, 365, (n, 30))
    pairs = np.zeros(n)
    for i in range(30):
        for j in range(i + 1, 30):
            pairs += days[:, i] == days[:, j]
    return _mean(pairs)
