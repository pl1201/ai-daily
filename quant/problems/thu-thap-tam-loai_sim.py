"""Mô phỏng cho bài `thu-thap-tam-loai`: tổng các biến hình học theo số loại đã có."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    total = np.zeros(n)
    for have in range(8):
        total += rng.geometric((8 - have) / 8, n)
    return _mean(total)
