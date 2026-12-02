"""Mô phỏng cho bài `so-lan-doi-dau-loi-nhuan`: phân phối t đối xứng, đếm số lần đổi dấu."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    x = rng.standard_t(4, (n, 20))  # đối xứng quanh 0, đuôi dày
    flips = (np.sign(x[:, 1:]) != np.sign(x[:, :-1])).sum(axis=1)
    return _mean(flips.astype(float))
