"""Thư viện alpha (ADR-0007): toán tử, bộ đánh giá an toàn, lint, dấu vân tay. Không gọi mạng."""

import json
import warnings
from pathlib import Path

import numpy as np
import pytest

from crawler import alpha_lab, alpha_ops, alphas
from crawler.lessons import LintError

ALPHA_MD = """---
title: "Alpha thử nghiệm"
family: reversal
expression: "-rank(delta(close, 5))"
horizon: "ngắn (vài ngày)"
data_category: "Giá - khối lượng"
status: draft
variants: []
references: []
---

## Ý tưởng kinh tế

Nội dung.

## Giải nghĩa biểu thức

Nội dung.

## Khi nào hỏng

Nội dung.
"""


@pytest.fixture(scope="module")
def panel():
    return alpha_lab.make_panel(3, days=320, assets=40)


# ------------------------------------------------------------------ toán tử


def test_rank_chuan_hoa_0_1_va_giu_nan():
    x = np.array([[3.0, 1.0, 2.0, np.nan], [10.0, 20.0, 30.0, 40.0]])
    r = alpha_ops.rank(x)
    assert r[0, 1] == 0 and r[0, 2] == 0.5 and r[0, 0] == 1 and np.isnan(r[0, 3])
    assert list(r[1]) == pytest.approx([0, 1 / 3, 2 / 3, 1])


def test_delay_delta_khong_nhin_tuong_lai():
    x = np.arange(1.0, 7.0).reshape(6, 1)
    assert np.isnan(alpha_ops.delay(x, 2)[:2]).all() and alpha_ops.delay(x, 2)[2, 0] == 1
    assert alpha_ops.delta(x, 2)[5, 0] == 2  # 6 - 4
    with pytest.raises(ValueError, match="tương lai"):
        alpha_ops._shift(x, -1)
    with pytest.raises(ValueError):
        alpha_ops.delay(x, 0)
    with pytest.raises(ValueError):
        alpha_ops.delay(x, 2.5)


def test_cua_so_truot_khop_numpy():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(60, 5))
    d = 7
    for t in (d - 1, 30, 59):
        w = x[t - d + 1 : t + 1]
        assert alpha_ops.ts_mean(x, d)[t] == pytest.approx(w.mean(axis=0))
        assert alpha_ops.ts_sum(x, d)[t] == pytest.approx(w.sum(axis=0))
        assert alpha_ops.stddev(x, d)[t] == pytest.approx(w.std(axis=0, ddof=1))
        assert alpha_ops.ts_max(x, d)[t] == pytest.approx(w.max(axis=0))
        assert alpha_ops.ts_min(x, d)[t] == pytest.approx(w.min(axis=0))
        assert alpha_ops.ts_rank(x, d)[t] == pytest.approx((w[:-1] < w[-1]).sum(axis=0) / (d - 1))
    assert np.isnan(alpha_ops.ts_mean(x, d)[d - 2]).all(), "cửa sổ chưa đủ thì NaN"
    y = rng.normal(size=(60, 5))
    expected = np.array([np.corrcoef(x[40:47, j], y[40:47, j])[0, 1] for j in range(5)])
    assert alpha_ops.correlation(x, y, 7)[46] == pytest.approx(expected)


def test_decay_linear_trong_so_giam_dan():
    x = np.zeros((6, 1))
    x[5] = 1.0  # chỉ hôm nay khác 0
    assert alpha_ops.decay_linear(x, 3)[5, 0] == pytest.approx(3 / 6)  # trọng số 3/(3+2+1)
    x = np.zeros((6, 1))
    x[3] = 1.0  # cách hôm nay 2 ngày: trọng số 1
    assert alpha_ops.decay_linear(x, 3)[5, 0] == pytest.approx(1 / 6)


def test_trung_hoa_nganh_tru_trung_binh_nhom():
    x = np.array([[1.0, 3.0, 10.0, 20.0]])
    out = alpha_ops.make_industry_neutralize(np.array([0, 0, 1, 1]))(x)
    assert list(out[0]) == [-1, 1, -5, 5]


def test_moi_toan_tu_co_giai_thich_va_nguoc_lai():
    assert alphas.check_operator_docs() == []


# ------------------------------------------------------------------ bộ đánh giá an toàn


@pytest.mark.parametrize(
    "bad",
    [
        "__import__('os').system('echo hi')",
        "close.mean()",
        "open[0]",
        "(lambda: 1)()",
        "rank(close, key=1)",
        "delay(close, 1)(close)",
        "[c for c in close]",
        "'abc'",
        "True",
        "foo(close)",
        "close if volume else open",
        "close and open",
        "~close",
        "close // open",
        "unknown_input + close",
    ],
)
def test_bieu_thuc_nguy_hiem_hoac_la_bi_tu_choi(panel, bad):
    with pytest.raises((alpha_lab.ExpressionError, ValueError)):
        alpha_lab.evaluate(bad, panel)


def test_bieu_thuc_hop_le_tra_dung_dang_va_khong_co_vo_cuc(panel):
    out = alpha_lab.evaluate("-rank(delta(close, 5) / delay(close, 5))", panel)
    assert out.shape == panel.shape and not np.isinf(out).any()
    assert np.isnan(out[:5]).all() and not np.isnan(out[6:]).any()
    assert np.nanmin(out) >= -1 and np.nanmax(out) <= 0
    cond = alpha_lab.evaluate("where(volume > ts_mean(volume, 20), 1, -1)", panel)
    assert set(np.unique(cond[~np.isnan(cond)])) <= {-1.0, 1.0}


def test_toan_tu_va_dau_vao_duoc_liet_ke_theo_thu_tu():
    tree = alpha_lab.parse("-rank(delta(close, 5) / delay(close, 5)) * rank(volume)")
    assert alpha_lab.used_operators(tree) == ["rank", "delta", "delay"]
    assert alpha_lab.used_inputs(tree) == {"close", "volume"}


def test_khong_ro_ri_thong_tin_tuong_lai(panel):
    """Đổi dữ liệu SAU ngày t không được làm đổi giá trị alpha tại ngày t."""
    expr = "rank(delay(close, 21) / delay(close, 252) - 1) + rank(ts_max(close, 60)) + decay_linear(rank(returns), 5)"
    cut = 300
    modified = alpha_lab.Panel({k: v.copy() for k, v in panel.data.items()}, panel.industry)
    for v in modified.data.values():
        v[cut + 1 :] = v[cut + 1 :] * 1.7 + 5.0
    a = alpha_lab.evaluate(expr, panel)
    b = alpha_lab.evaluate(expr, modified)
    assert np.allclose(a[: cut + 1], b[: cut + 1], equal_nan=True)
    assert not np.allclose(a[cut + 1 :], b[cut + 1 :], equal_nan=True)


# ------------------------------------------------------------------ dữ liệu giả và dấu vân tay


def test_bang_gia_deterministic_va_hop_ly():
    a, b = (
        alpha_lab.make_panel(5, days=100, assets=10),
        alpha_lab.make_panel(5, days=100, assets=10),
    )
    assert all(np.array_equal(a.data[k], b.data[k], equal_nan=True) for k in a.data)
    d = a.data
    assert (d["high"] >= np.maximum(d["open"], d["close"])).all() and (
        d["low"] <= np.minimum(d["open"], d["close"])
    ).all()
    assert (d["volume"] > 0).all() and (d["close"] > 0).all()


def test_hieu_ung_dao_chieu_chi_xuat_hien_o_bang_co_cai_san():
    expr = "-rank(delta(close, 5) / delay(close, 5))"
    null = alpha_lab.make_panel(7)
    planted = alpha_lab.make_panel(7, planted=True)
    s_null = alpha_lab.stats(alpha_lab.evaluate(expr, null), null)
    s_planted = alpha_lab.stats(alpha_lab.evaluate(expr, planted), planted)
    assert s_planted["sharpe"] > 2 and s_planted["ic"] > 0.01
    assert abs(s_null["sharpe"]) < 2.5 and abs(s_null["ic"]) < 0.01, (
        "dữ liệu ngẫu nhiên thuần: không có tín hiệu"
    )


def test_dong_luong_thua_o_bang_co_dao_chieu():
    expr = "rank(ts_mean(returns, 60) / stddev(returns, 60))"
    planted = alpha_lab.make_panel(11, planted=True)
    assert alpha_lab.stats(alpha_lab.evaluate(expr, planted), planted)["sharpe"] < 0.5


def test_decay_giam_turnover():
    p = alpha_lab.make_panel(2)
    base = alpha_lab.stats(alpha_lab.evaluate("-rank(delta(close, 5) / delay(close, 5))", p), p)[
        "turnover"
    ]
    smooth = alpha_lab.stats(
        alpha_lab.evaluate("decay_linear(-rank(delta(close, 5) / delay(close, 5)), 5)", p), p
    )["turnover"]
    assert smooth < base * 0.8


def test_tuong_quan_tu_than_bang_1_va_doi_xung():
    fp = alpha_lab.fingerprint({"a": "rank(close)", "b": "-rank(close)", "c": "rank(volume)"})
    c = fp["correlation"]
    assert (
        c["a"]["a"] == 1
        and c["a"]["b"] == pytest.approx(-1, abs=1e-6)
        and c["a"]["c"] == c["c"]["a"]
    )


# ------------------------------------------------------------------ lint và kho thật


def write(tmp_path: Path, name="alpha-thu", text=ALPHA_MD) -> Path:
    path = tmp_path / f"{name}.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_lint_alpha_hop_le(tmp_path):
    assert alphas.load_alpha(write(tmp_path)).meta.family == "reversal"


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ('expression: "-rank(delta(close, 5))"', 'expression: "close.mean()"', "toán tử|cú pháp"),
        ('expression: "-rank(delta(close, 5))"', 'expression: "rank(gia_la)"', "đầu vào lạ"),
        ("## Khi nào hỏng", "## Rủi ro", "các mục"),
        ("family: reversal", "family: khong-co", "family"),
        ("status: draft", "status: reviewed", "last_verified"),
        (
            "variants: []",
            "variants: [{expression: 'rank(close)', note: 'ghi chú đủ dài'}, {expression: 'rank(open)', note: 'ghi chú đủ dài'}, {expression: 'rank(low)', note: 'ghi chú đủ dài'}, {expression: 'rank(high)', note: 'ghi chú đủ dài'}]",
            "tối đa 3 biến thể",
        ),
        (
            "variants: []",
            "variants: [{expression: 'delay(close, 0)', note: 'ghi chú đủ dài'}]",
            "variants",
        ),
    ],
)
def test_lint_alpha_sai(tmp_path, old, new, message):
    with pytest.raises(LintError, match=message):
        alphas.load_alpha(write(tmp_path, text=ALPHA_MD.replace(old, new)))


def test_lint_trung_bieu_thuc(tmp_path):
    write(tmp_path, "a-mot")
    write(tmp_path, "a-hai")
    with pytest.raises(LintError, match="trùng biểu thức"):
        alphas.load_all(tmp_path)


@pytest.fixture(scope="module")
def real():
    return alphas.load_all()


def test_kho_that(real):
    assert len(real) >= 12
    assert {a.meta.family for a in real} == set(alphas.FAMILY_LABEL), "đủ 6 họ alpha"
    assert all(a.meta.status == "draft" for a in real), "alpha mới viết luôn để draft"
    assert all(len(a.meta.variants) <= 3 for a in real)


def test_khong_sao_chep_cong_thuc_101_formulaic_alphas(real):
    """Bản quyền công thức thuộc WorldQuant (Phụ lục B của bài). Không được có biểu thức trùng các ví dụ đã đọc."""
    quoted = [
        "(close - open) / ((high - low) + .001)",
        "-1 * correlation(rank(open), rank(volume), 10)",
        "-1 * correlation(open, volume, 10)",
    ]
    norm = lambda s: s.replace(" ", "").replace("(", "").replace(")", "")  # noqa: E731
    for a in real:
        for expr in [a.meta.expression, *[v.expression for v in a.meta.variants]]:
            assert all(norm(q) not in norm(expr) for q in quoted), (
                f"{a.slug} trùng công thức đã có bản quyền"
            )


def test_bai_arxiv_chi_duoc_dan_lam_tai_lieu_doc_them(real):
    for a in real:
        for r in a.meta.references:
            assert (
                "chưa tự đọc" in r.note
                or "Chưa tự đọc" in r.note
                or "chưa tự đọc" in r.note.lower()
            )


def test_dau_van_tay_da_commit_con_moi(real):
    stale = alphas.compare(alphas.compute(real), alphas.ALPHAS_DIR / alphas.FINGERPRINTS)
    assert not stale, "\n".join(stale)


def test_dau_van_tay_tai_lap_duoc_va_phat_hien_doi_bieu_thuc(tmp_path, real):
    first = alphas.compute(real[:2])
    again = alphas.compute(real[:2])
    assert first == again
    path = tmp_path / "fp.json"
    path.write_text(json.dumps(first), encoding="utf-8")
    assert alphas.compare(first, path) == []
    tampered = json.loads(json.dumps(first))
    slug = real[0].slug
    tampered["alphas"][slug]["null"]["sharpe"] += 0.5
    path.write_text(json.dumps(tampered), encoding="utf-8")
    assert "sharpe" in alphas.compare(first, path)[0]


def test_khong_canh_bao_numpy_khi_chay_thu_vien(real):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        alpha_lab.evaluate(real[0].meta.expression, alpha_lab.make_panel(1, days=300, assets=20))
