"""Mô phỏng cho bài `thoi-gian-thoat-hai-bien`: đếm số bước tới khi chạm -4 hoặc +6."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    pos = np.zeros(n, dtype=int)
    steps = np.zeros(n)
    active = np.arange(n)
    while active.size:
        pos[active] += rng.integers(0, 2, active.size) * 2 - 1
        steps[active] += 1
        active = active[(pos[active] > -4) & (pos[active] < 6)]
    return _mean(steps)
