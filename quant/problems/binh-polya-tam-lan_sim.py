"""Mô phỏng cho bài `binh-polya-tam-lan`: mô phỏng bình Pólya."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    red = np.ones(n)
    blue = np.ones(n)
    drawn_red = np.zeros(n)
    for _ in range(8):
        is_red = rng.random(n) < red / (red + blue)
        red += is_red
        blue += ~is_red
        drawn_red += is_red
    return _prob(drawn_red == 4)
