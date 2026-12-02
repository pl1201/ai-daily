"""Mô phỏng cho bài `phan-bo-dung-ba-che-do`: chạy 80 bước từ trạng thái bất kỳ, đếm tỉ lệ ở chế độ tăng."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    trans = np.cumsum(np.array([[0.8, 0.1, 0.1], [0.2, 0.7, 0.1], [0.3, 0.3, 0.4]]), axis=1)
    state = np.full(n, 2)  # xuất phát từ "đi ngang"; chuỗi hòa trộn nhanh nên 80 bước là dư
    for _ in range(80):
        u = rng.random(n)
        state = (u[:, None] > trans[state]).sum(axis=1)
    return _prob(state == 0)
