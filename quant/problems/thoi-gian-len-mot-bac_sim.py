"""Mô phỏng cho bài `thoi-gian-len-mot-bac`: đếm số bước tới khi chạm +1."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    pos = np.zeros(n, dtype=int)
    steps = np.zeros(n)
    active = np.arange(n)
    while active.size:
        pos[active] += np.where(rng.random(active.size) < 0.6, 1, -1)
        steps[active] += 1
        active = active[pos[active] < 1]
    return _mean(steps)
