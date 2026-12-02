"""Mô phỏng cho bài `tung-xuc-xac-den-khi-ra-sau`: điều kiện hóa các dãy chẵn trước lần ra 6."""

import numpy as np


def _mean(x):
    """Ước lượng kỳ vọng và sai số chuẩn từ mảng mẫu."""
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(x.size))


def simulate(rng, n):
    rolls = rng.integers(1, 7, (n, 30))
    first_six = (rolls == 6).argmax(axis=1)  # chỉ số lần ra 6 đầu tiên (nếu có)
    has_six = (rolls == 6).any(axis=1)
    before = np.arange(30)[None, :] < first_six[:, None]
    all_even_before = ((rolls % 2 == 0) | ~before).all(axis=1)
    keep = has_six & all_even_before
    return _mean((first_six[keep] + 1).astype(float))
