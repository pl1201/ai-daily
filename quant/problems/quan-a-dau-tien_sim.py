"""Mô phỏng cho bài `quan-a-dau-tien`: vị trí con át đầu tiên trong bộ bài xáo."""

import numpy as np

N = 200000


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    deck = rng.random((n, 52)).argsort(axis=1)  # deck[:, k] = lá ở vị trí k; lá 0..3 là bốn con át
    first = (deck < 4).argmax(axis=1) + 1
    return _mean(first.astype(float))
