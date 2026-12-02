"""Mô phỏng cho bài `chuoi-nam-lan-ngua`: mô phỏng tới khi có 5 lần ngửa liên tiếp."""

import numpy as np

N = 200000


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    run = np.zeros(n, dtype=int)
    steps = np.zeros(n)
    active = np.arange(n)
    while active.size:
        heads = rng.random(active.size) < 0.5
        run[active] = np.where(heads, run[active] + 1, 0)
        steps[active] += 1
        active = active[run[active] < 5]
    return _mean(steps)
