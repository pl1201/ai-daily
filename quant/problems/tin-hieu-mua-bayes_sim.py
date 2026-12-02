"""Mô phỏng cho bài `tin-hieu-mua-bayes`: lấy mẫu chế độ và tín hiệu, giữ các lần tín hiệu bật."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    up = rng.random(n) < 0.3
    fire = rng.random(n) < np.where(up, 0.8, 0.25)
    return _prob(up[fire])
