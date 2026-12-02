"""Mô phỏng cho bài `lon-thu-hai-trong-nam`: thống kê thứ tự thứ 4 trong 5 số đều."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    x = np.sort(rng.random((n, 5)), axis=1)
    return _mean(x[:, 3])
