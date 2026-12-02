"""Mô phỏng cho bài `suc-manh-sau-bonferroni`: xác suất vượt ngưỡng Bonferroni."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    z = rng.normal(3.0, 1.0, n)
    return _prob(np.abs(z) > 2.807033768)
