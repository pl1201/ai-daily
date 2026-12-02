"""Mô phỏng cho bài `do-rong-min-max-bay-mau`: hiệu giữa max và min của 7 số đều."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    x = rng.random((n, 7))
    return _mean(x.max(axis=1) - x.min(axis=1))
