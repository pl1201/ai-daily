"""Mô phỏng cho bài `nam-canh-cua`: mô phỏng người dẫn chương trình mở 3 cửa."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    prize = rng.integers(0, 5, n)
    # Nếu cửa 1 (chỉ số 0) trúng thì người dẫn giữ lại ngẫu nhiên một trong 4 cửa còn lại; ngược lại giữ cửa có thưởng.
    other = rng.integers(1, 5, n)
    remaining = np.where(prize == 0, other, prize)
    return _prob(remaining == prize)
