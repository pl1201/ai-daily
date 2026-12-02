"""Mô phỏng cho bài `sau-the-hai-mat`: rút thẻ, chọn mặt ngửa, giữ các lần thấy đỏ."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    faces = np.array([[1, 1], [1, 1], [1, 0], [0, 0], [0, 0], [0, 0]])  # 1 = đỏ
    card = rng.integers(0, 6, n)
    up = rng.integers(0, 2, n)
    top = faces[card, up]
    bottom = faces[card, 1 - up]
    return _prob(bottom[top == 1] == 1)
