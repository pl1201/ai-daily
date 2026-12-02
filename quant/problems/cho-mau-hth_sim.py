"""Mô phỏng cho bài `cho-mau-hth`: tìm lần đầu xuất hiện HTH."""

import numpy as np

N = 200000


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    flips = rng.integers(0, 2, (n, 150))
    hit = (flips[:, :-2] == 1) & (flips[:, 1:-1] == 0) & (flips[:, 2:] == 1)
    first_end = hit.argmax(axis=1) + 3  # số lần tung tại lúc HTH vừa hoàn thành
    return _mean(first_end.astype(float))
