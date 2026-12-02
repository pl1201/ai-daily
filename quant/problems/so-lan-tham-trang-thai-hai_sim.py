"""Mô phỏng cho bài `so-lan-tham-trang-thai-hai`: đếm số lần ở trạng thái 2 trước khi hấp thụ."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    state = np.zeros(n, dtype=int)
    visits = np.zeros(n)
    active = np.arange(n)
    while active.size:
        u = rng.random(active.size)
        s = state[active]
        nxt = np.where(
            s == 0,
            np.where(u < 0.5, 0, np.where(u < 0.8, 1, 2)),
            np.where(u < 0.2, 0, np.where(u < 0.6, 1, 2)),
        )
        state[active] = nxt
        visits[active] += nxt == 1
        active = active[nxt != 2]
    return _mean(visits)
