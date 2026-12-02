"""Mô phỏng cho bài `thoi-gian-cham-trang-thai-cuoi`: mô phỏng tới khi chạm trạng thái hấp thụ."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    state = np.zeros(n, dtype=int)
    steps = np.zeros(n)
    active = np.arange(n)
    while active.size:
        u = rng.random(active.size)
        s = state[active]
        state[active] = np.where(
            s == 0, np.where(u < 0.5, 0, 1), np.where(u < 0.25, 0, np.where(u < 0.75, 1, 2))
        )
        steps[active] += 1
        active = active[state[active] != 2]
    return _mean(steps)
