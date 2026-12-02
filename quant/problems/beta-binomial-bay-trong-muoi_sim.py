"""Mô phỏng cho bài `beta-binomial-bay-trong-muoi`: lấy mẫu từ tiên nghiệm đều và giữ các lần có 7 thắng."""

import numpy as np

N = 1500000


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    theta = rng.random(n)
    wins = rng.binomial(10, theta)
    keep = wins == 7
    next_win = rng.random(n) < theta
    return _prob(next_win[keep])
