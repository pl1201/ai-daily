"""Mô phỏng cho bài `cap-dao-thu-tu-khop`: đếm cặp đảo trong hoán vị ngẫu nhiên."""

import numpy as np

N = 100000


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    order = rng.random((n, 10)).argsort(axis=1)  # order[:, k] = lệnh khớp ở vị trí k
    position = order.argsort(axis=1)  # position[:, i] = vị trí khớp của lệnh i
    inversions = np.zeros(n)
    for i in range(10):
        for j in range(i + 1, 10):
            inversions += position[:, j] < position[:, i]
    return _mean(inversions)
