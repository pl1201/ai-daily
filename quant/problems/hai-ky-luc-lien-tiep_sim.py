"""Mô phỏng cho bài `hai-ky-luc-lien-tiep`: hai biến cố đỉnh mới."""

import numpy as np


def _prob(hits):
    """Ước lượng xác suất và sai số chuẩn từ mảng boolean."""
    p = hits.mean()
    return float(p), float(np.sqrt(p * (1 - p) / hits.size))


def simulate(rng, n):
    x = rng.random((n, 6))
    record6 = x[:, 5] > x[:, :5].max(axis=1)
    record5 = x[:, 4] > x[:, :4].max(axis=1)
    return _prob(record6 & ~record5)
