"""Mô phỏng cho bài `do-thi-tam-giac-co-duoi`: bước đi ngẫu nhiên 100 bước trên đồ thị."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    neighbors = np.array(
        [[1, 2, 0], [0, 2, 0], [0, 1, 3], [2, 0, 0]]
    )  # đỉnh kề, đệm thêm bằng giá trị bất kỳ
    degree = np.array([2, 2, 3, 1])
    state = np.zeros(n, dtype=int)
    for _ in range(100):
        pick = (rng.random(n) * degree[state]).astype(int)
        state = neighbors[state, pick]
    return _prob(state == 3)
