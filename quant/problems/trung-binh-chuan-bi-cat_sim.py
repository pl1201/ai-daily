"""Mô phỏng cho bài `trung-binh-chuan-bi-cat`: trung bình của chuẩn tắc bị cắt tại 1."""

import numpy as np

N = 2000000


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    z = rng.standard_normal(n)
    return _mean(z[z > 1])
