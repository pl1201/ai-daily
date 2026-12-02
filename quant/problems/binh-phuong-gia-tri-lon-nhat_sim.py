"""Mô phỏng cho bài `binh-phuong-gia-tri-lon-nhat`: bình phương của max của 5 điểm đều trên [0,12]."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    m = rng.random((n, 5)).max(axis=1) * 12
    return _mean(m**2)
