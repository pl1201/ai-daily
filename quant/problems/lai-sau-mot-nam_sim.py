"""Mô phỏng cho bài `lai-sau-mot-nam`: cộng 252 lợi nhuận ngày."""

import numpy as np

N = 60000


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    daily_mean = 1 / 252
    daily_sd = 1 / np.sqrt(252)
    total = np.empty(n)
    for start in range(0, n, 20_000):
        size = min(20_000, n - start)
        total[start : start + size] = rng.normal(daily_mean, daily_sd, (size, 252)).sum(axis=1)
    return _prob(total > 0)
