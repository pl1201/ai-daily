"""Mô phỏng cho bài `so-doan-cung-mat`: đếm số đoạn."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    heads = rng.random((n, 30)) < 0.7
    runs = 1 + (heads[:, 1:] != heads[:, :-1]).sum(axis=1)
    return _mean(runs.astype(float))
