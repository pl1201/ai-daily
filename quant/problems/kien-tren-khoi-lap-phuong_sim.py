"""Mô phỏng cho bài `kien-tren-khoi-lap-phuong`: mô phỏng kiến bò trên 3 bit."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    pos = np.zeros(n, dtype=int)  # đỉnh là số nhị phân 3 bit, đích là 0b111
    steps = np.zeros(n)
    active = np.arange(n)
    while active.size:
        pos[active] ^= 1 << rng.integers(0, 3, active.size)
        steps[active] += 1
        active = active[pos[active] != 7]
    return _mean(steps)
