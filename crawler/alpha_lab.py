"""Bộ đánh giá biểu thức alpha an toàn, bảng dữ liệu GIẢ và "dấu vân tay" (ADR-0007).

- `evaluate(expr, panel)` duyệt cây cú pháp, chỉ cho phép số, tên đầu vào, toán tử đã đăng ký và + - * / ** so sánh.
- `make_panel` tạo dữ liệu giá-khối lượng giả: một bảng ngẫu nhiên thuần và một bảng cài sẵn hiệu ứng đảo chiều.
- `fingerprint` đo turnover, Sharpe (gộp, trễ 1 ngày), IC và tương quan giữa các alpha.
Mọi con số chỉ để minh họa cơ chế; không phải kết quả trên dữ liệu thị trường thật.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass

import numpy as np

from crawler import alpha_ops as ops

WARMUP = 260  # bỏ các ngày đầu: cửa sổ dài nhất (252) chưa đủ dữ liệu
ALLOWED_BINOPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)
ALLOWED_CMPS = (ast.Lt, ast.Gt, ast.LtE, ast.GtE, ast.Eq)


class ExpressionError(ValueError):
    """Biểu thức sai cú pháp hoặc dùng thứ không được phép."""


def parse(expr: str) -> ast.Expression:
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError as exc:
        raise ExpressionError(f"sai cú pháp: {exc.msg}") from exc
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in ops.OPERATORS:
                raise ExpressionError("chỉ được gọi toán tử đã đăng ký")
            if node.keywords:
                raise ExpressionError("không dùng đối số có tên")
        elif isinstance(node, ast.Name):
            pass  # kiểm ở used_names (tên toán tử hay đầu vào)
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, int | float):
                raise ExpressionError("chỉ cho phép hằng số")
        elif isinstance(node, ast.BinOp):
            if not isinstance(node.op, ALLOWED_BINOPS):
                raise ExpressionError("phép toán không được phép")
        elif isinstance(node, ast.UnaryOp):
            if not isinstance(node.op, ast.USub | ast.UAdd):
                raise ExpressionError("phép toán một ngôi không được phép")
        elif isinstance(node, ast.Compare):
            if not all(isinstance(op, ALLOWED_CMPS) for op in node.ops):
                raise ExpressionError("phép so sánh không được phép")
        elif not isinstance(
            node,
            ast.Expression | ast.Load | ast.operator | ast.unaryop | ast.cmpop,
        ):
            raise ExpressionError(f"cú pháp không được phép: {type(node).__name__}")
    unknown = used_inputs(tree) - set(ops.INPUTS)
    if unknown:
        raise ExpressionError(f"đầu vào lạ: {sorted(unknown)}")
    return tree


def used_operators(tree: ast.Expression) -> list[str]:
    """Toán tử xuất hiện, theo thứ tự lần đầu gặp."""
    seen: list[str] = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id not in seen
        ):
            seen.append(node.func.id)
    return seen


def used_inputs(tree: ast.Expression) -> set[str]:
    func_names = {
        n.func.id
        for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
    }
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id not in func_names}


@dataclass(frozen=True)
class Panel:
    data: dict[str, np.ndarray]
    industry: np.ndarray

    @property
    def shape(self) -> tuple[int, int]:
        return self.data["close"].shape


def evaluate(expr: str, panel: Panel) -> np.ndarray:
    tree = parse(expr)
    env: dict = {**ops.OPERATORS, **panel.data}
    env["industry_neutralize"] = ops.make_industry_neutralize(panel.industry)
    code = compile(tree, "<alpha>", "eval")
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        out = eval(code, {"__builtins__": {}}, env)  # noqa: S307 - cây cú pháp đã được lọc nghiêm ngặt ở parse()
    out = np.asarray(out, dtype=float)
    if out.shape != panel.shape:
        raise ExpressionError("kết quả phải có dạng (ngày, mã)")
    return np.where(np.isfinite(out), out, np.nan)


def make_panel(seed: int, *, days: int = 1000, assets: int = 200, planted: bool = False) -> Panel:
    """Dữ liệu giá-khối lượng giả. `planted=True` cài hiệu ứng đảo chiều: lợi nhuận hôm nay chịu kéo ngược
    một phần của trung bình 5 ngày trước. Bảng còn lại là bước đi ngẫu nhiên thuần (không có tín hiệu)."""
    rng = np.random.default_rng(seed)
    sigma = np.exp(rng.normal(np.log(0.018), 0.3, assets))  # độ biến động ngày theo mã
    gap = 0.4 * sigma * rng.standard_normal((days, assets))
    intraday = 0.9 * sigma * rng.standard_normal((days, assets))
    ret = np.zeros((days, assets))
    for t in range(1, days):
        base = (1 + gap[t]) * (1 + intraday[t]) - 1
        pull = -0.03 * ret[max(0, t - 5) : t].mean(axis=0) if planted and t > 1 else 0.0
        ret[t] = base + pull
    close = 100 * np.cumprod(1 + ret, axis=0)
    prev = np.vstack([np.full((1, assets), 100.0), close[:-1]])
    open_ = prev * (1 + gap)
    wick_hi = 0.3 * sigma * np.abs(rng.standard_normal((days, assets)))
    wick_lo = 0.3 * sigma * np.abs(rng.standard_normal((days, assets)))
    high = np.maximum(open_, close) * (1 + wick_hi)
    low = np.minimum(open_, close) * (1 - wick_lo)
    base_volume = np.exp(rng.normal(13, 0.7, assets))
    volume = (
        base_volume
        * np.exp(0.3 * rng.standard_normal((days, assets)))
        * (1 + 0.5 * np.abs(ret) / sigma)
    )
    data = {
        "open": open_,
        "high": high,
        "low": low,
        "close": close,
        "volume": volume,
        "vwap": (open_ + high + low + close) / 4,
        "returns": np.vstack([np.full((1, assets), np.nan), close[1:] / close[:-1] - 1]),
    }
    return Panel(data, np.arange(assets) % 10)


def _nanmean_1d(x: np.ndarray) -> float:
    valid = x[~np.isnan(x)]
    return float(valid.mean()) if valid.size else float("nan")


def weights(values: np.ndarray) -> np.ndarray:
    """Trung hòa (trừ trung bình cắt ngang) rồi chuẩn hóa tổng |w| = 1. NaN thành 0."""
    v = np.where(np.isnan(values), np.nan, values)
    v = v - ops.nanmean(v)
    w = np.nan_to_num(v)
    total = np.abs(w).sum(axis=1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(total > 0, w / total, 0.0)


def stats(values: np.ndarray, panel: Panel) -> dict[str, float]:
    """Sharpe năm hóa (gộp chi phí, trễ 1 ngày), turnover trung bình mỗi ngày, IC trung bình."""
    w = weights(values)
    ret = np.nan_to_num(panel.data["returns"])
    pnl = (w[:-1] * ret[1:]).sum(axis=1)[WARMUP:]
    turnover = (np.abs(np.diff(w, axis=0)).sum(axis=1) / 2)[WARMUP:]
    ranks_alpha = ops.rank(values)[:-1]
    ranks_ret = ops.rank(panel.data["returns"])[1:]
    a = ranks_alpha - ops.nanmean(ranks_alpha)
    r = ranks_ret - ops.nanmean(ranks_ret)
    with np.errstate(divide="ignore", invalid="ignore"):
        ic = np.nansum(a * r, axis=1) / np.sqrt(np.nansum(a * a, axis=1) * np.nansum(r * r, axis=1))
    ic = ic[WARMUP:]
    return {
        "sharpe": float(pnl.mean() / pnl.std(ddof=1) * np.sqrt(252)),
        "turnover": float(turnover.mean()),
        "ic": float(_nanmean_1d(ic)),
    }


def mean_cross_correlation(a: np.ndarray, b: np.ndarray) -> float:
    """Trung bình theo ngày của tương quan hạng cắt ngang giữa hai alpha."""
    ra, rb = ops.rank(a)[WARMUP:], ops.rank(b)[WARMUP:]
    ra = ra - ops.nanmean(ra)
    rb = rb - ops.nanmean(rb)
    with np.errstate(divide="ignore", invalid="ignore"):
        c = np.nansum(ra * rb, axis=1) / np.sqrt(
            np.nansum(ra * ra, axis=1) * np.nansum(rb * rb, axis=1)
        )
    return float(_nanmean_1d(c))


def fingerprint(expressions: dict[str, str], seed: int = 20261202) -> dict:
    """Dấu vân tay của các alpha trên hai bảng giả (ngẫu nhiên thuần và có hiệu ứng đảo chiều)."""
    null_panel = make_panel(seed)
    planted_panel = make_panel(seed + 1, planted=True)
    values_null = {slug: evaluate(expr, null_panel) for slug, expr in expressions.items()}
    values_planted = {slug: evaluate(expr, planted_panel) for slug, expr in expressions.items()}
    slugs = list(expressions)
    corr = {
        a: {
            b: round(1.0 if a == b else mean_cross_correlation(values_null[a], values_null[b]), 3)
            for b in slugs
        }
        for a in slugs
    }

    def rounded(d: dict[str, float]) -> dict[str, float]:
        return {k: round(v, 4) for k, v in d.items()}

    return {
        "seed": seed,
        "shape": list(null_panel.shape),
        "alphas": {
            slug: {
                "null": rounded(stats(values_null[slug], null_panel)),
                "planted": rounded(stats(values_planted[slug], planted_panel)),
            }
            for slug in slugs
        },
        "correlation": corr,
    }
