"""Mô phỏng cho bài `luc-giac-toi-dinh-doi-dien`: bước đi trên vòng 6 đỉnh tới đỉnh đối diện."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    pos = np.zeros(n, dtype=int)
    steps = np.zeros(n)
    active = np.arange(n)
    while active.size:
        pos[active] = (pos[active] + rng.integers(0, 2, active.size) * 2 - 1) % 6
        steps[active] += 1
        active = active[pos[active] != 3]
    return _mean(steps)
