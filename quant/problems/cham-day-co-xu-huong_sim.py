"""Mô phỏng cho bài `cham-day-co-xu-huong`: theo dõi bước đi tới khi chạm -3 hoặc rất xa."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    pos = np.zeros(n, dtype=int)
    hit = np.zeros(n, dtype=bool)
    active = np.arange(n)
    while active.size:
        pos[active] += np.where(rng.random(active.size) < 0.6, 1, -1)
        hit[active[pos[active] <= -3]] = True
        # Đã chạm -3, hoặc ở rất xa phía trên (xác suất quay lại < 1e-5): dừng theo dõi.
        active = active[(pos[active] > -3) & (pos[active] < 30)]
    return _prob(hit)
