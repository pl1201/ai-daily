"""Toán tử cho thư viện alpha (ADR-0007). Mọi mảng có dạng (số ngày, số mã).

Định nghĩa do dự án TỰ viết, theo các khái niệm quen thuộc của quant (xếp hạng cắt ngang, độ trễ, cửa sổ trượt).
KHÔNG sao chép từ tài liệu của WorldQuant BRAIN hay từ bài "101 Formulaic Alphas"; cú pháp và ngữ nghĩa BRAIN có
thể khác. Cửa sổ chưa đủ dữ liệu cho NaN (không bao giờ nhìn dữ liệu tương lai).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

Array = np.ndarray


def nanmean(x: Array, axis: int = 1) -> Array:
    """Trung bình bỏ qua NaN; hàng toàn NaN cho NaN mà không phát cảnh báo."""
    valid = ~np.isnan(x)
    count = valid.sum(axis=axis, keepdims=True)
    total = np.where(valid, x, 0.0).sum(axis=axis, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(count > 0, total / count, np.nan)


def _shift(x: Array, k: int) -> Array:
    """Giá trị của k ngày trước (hàng đầu là NaN)."""
    if k < 0:
        raise ValueError("không được nhìn dữ liệu tương lai (độ trễ âm)")
    if k == 0:
        return x
    out = np.full_like(x, np.nan, dtype=float)
    out[k:] = x[:-k]
    return out


def _window(d: float) -> int:
    n = int(d)
    if n < 1 or n != d:
        raise ValueError(f"cửa sổ phải là số nguyên dương, nhận {d}")
    return n


def rank(x: Array) -> Array:
    """Xếp hạng cắt ngang mỗi ngày, chuẩn hóa về [0, 1]; NaN giữ nguyên."""
    x = np.asarray(x, dtype=float)
    nan = np.isnan(x)
    order = np.where(nan, np.inf, x).argsort(axis=1, kind="stable").argsort(axis=1, kind="stable")
    n = (~nan).sum(axis=1, keepdims=True)
    out = order / np.maximum(n - 1, 1)
    return np.where(nan | (n < 2), np.nan, out)


def delay(x: Array, d: float) -> Array:
    return _shift(x, _window(d))


def delta(x: Array, d: float) -> Array:
    return x - _shift(x, _window(d))


def ts_sum(x: Array, d: float) -> Array:
    out = x.astype(float).copy()
    for k in range(1, _window(d)):
        out = out + _shift(x, k)
    return out


def ts_mean(x: Array, d: float) -> Array:
    return ts_sum(x, d) / _window(d)


def stddev(x: Array, d: float) -> Array:
    n = _window(d)
    if n < 2:
        raise ValueError("stddev cần cửa sổ >= 2")
    mean = ts_mean(x, n)
    acc = (x - mean) ** 2
    for k in range(1, n):
        acc = acc + (_shift(x, k) - mean) ** 2
    return np.sqrt(acc / (n - 1))


def ts_max(x: Array, d: float) -> Array:
    out = x.astype(float).copy()
    for k in range(1, _window(d)):
        out = np.maximum(out, _shift(x, k))
    return out


def ts_min(x: Array, d: float) -> Array:
    out = x.astype(float).copy()
    for k in range(1, _window(d)):
        out = np.minimum(out, _shift(x, k))
    return out


def ts_rank(x: Array, d: float) -> Array:
    """Hạng của giá trị hôm nay trong d ngày gần nhất của chính mã đó, chuẩn hóa về [0, 1]."""
    n = _window(d)
    if n < 2:
        raise ValueError("ts_rank cần cửa sổ >= 2")
    below = np.zeros_like(x, dtype=float)
    for k in range(1, n):
        below = below + (_shift(x, k) < x)
    valid = ~np.isnan(ts_sum(x, n))
    return np.where(valid, below / (n - 1), np.nan)


def correlation(x: Array, y: Array, d: float) -> Array:
    """Tương quan chuỗi thời gian của x và y trong d ngày gần nhất, theo từng mã."""
    n = _window(d)
    if n < 3:
        raise ValueError("correlation cần cửa sổ >= 3")
    mx, my = ts_mean(x, n), ts_mean(y, n)
    sxy = (x - mx) * (y - my)
    sxx = (x - mx) ** 2
    syy = (y - my) ** 2
    for k in range(1, n):
        dx, dy = _shift(x, k) - mx, _shift(y, k) - my
        sxy, sxx, syy = sxy + dx * dy, sxx + dx * dx, syy + dy * dy
    with np.errstate(divide="ignore", invalid="ignore"):
        return sxy / np.sqrt(sxx * syy)


def decay_linear(x: Array, d: float) -> Array:
    """Trung bình trượt d ngày với trọng số giảm tuyến tính d, d-1, ..., 1 (chuẩn hóa tổng bằng 1)."""
    n = _window(d)
    weights = np.arange(n, 0, -1, dtype=float)
    out = np.zeros_like(x, dtype=float)
    for k in range(n):
        out = out + weights[k] * _shift(x, k)
    return out / weights.sum()


def scale(x: Array) -> Array:
    """Chia để tổng |x| mỗi ngày bằng 1."""
    total = np.nansum(np.abs(x), axis=1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(total > 0, x / total, np.nan)


def where(cond: Array, a: Array, b: Array) -> Array:
    return np.where(cond, a, b)


def make_industry_neutralize(industry: Array) -> Callable[[Array], Array]:
    """Trừ trung bình theo nhóm ngành mỗi ngày (cắt ngang). `industry` có độ dài bằng số mã."""
    groups = np.asarray(industry)

    def industry_neutralize(x: Array) -> Array:
        out = np.array(x, dtype=float, copy=True)
        for g in np.unique(groups):
            cols = groups == g
            out[:, cols] = x[:, cols] - nanmean(x[:, cols])
        return out

    return industry_neutralize


def _sign(x: Array) -> Array:
    return np.sign(x)


def _abs(x: Array) -> Array:
    return np.abs(x)


def _log(x: Array) -> Array:
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.log(x)


# Tên -> hàm. `industry_neutralize` được gắn riêng theo từng bảng dữ liệu (cần nhóm ngành).
OPERATORS: dict[str, Callable] = {
    "rank": rank,
    "delay": delay,
    "delta": delta,
    "ts_sum": ts_sum,
    "ts_mean": ts_mean,
    "stddev": stddev,
    "ts_max": ts_max,
    "ts_min": ts_min,
    "ts_rank": ts_rank,
    "correlation": correlation,
    "decay_linear": decay_linear,
    "scale": scale,
    "where": where,
    "sign": _sign,
    "abs": _abs,
    "log": _log,
    "industry_neutralize": None,  # type: ignore[dict-item]
}
INPUTS = ("open", "high", "low", "close", "volume", "vwap", "returns")
