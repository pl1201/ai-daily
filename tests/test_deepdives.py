"""Gói Đào sâu (ADR-0009): lint front-matter, link mã ghim commit, lời giải mẫu chạy được."""

import shutil
from pathlib import Path

import pytest

from crawler import deepdives
from crawler.lessons import LintError

ROOT = Path(__file__).resolve().parent.parent
GOOD = ROOT / "deepdives" / "linear-attention-delta-rule.md"


@pytest.fixture
def pack_dir(tmp_path):
    shutil.copy(GOOD, tmp_path / GOOD.name)
    (tmp_path / "linear-attention-delta-rule_solution.py").write_text(
        "print('ok')\n", encoding="utf-8"
    )
    return tmp_path


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_kho_that_hop_le_va_luon_la_nhap():
    dives = deepdives.load_all_deepdives()
    assert {d.meta.domain for d in dives} == {"ai", "quant"}, "có cả gói AI/ML lẫn Quant"
    assert all(d.meta.status == "draft" for d in dives)
    assert all(len(d.meta.ladder) == 5 for d in dives)


def test_loi_giai_mau_that_chay_duoc():
    for d in deepdives.load_all_deepdives():
        ok, out = deepdives.run_solution(d)
        assert ok, out


def test_goi_hop_le_trong_thu_muc_tam(pack_dir):
    assert [d.slug for d in deepdives.load_all_deepdives(pack_dir)] == [
        "linear-attention-delta-rule"
    ]


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        (
            "blob/39f2d4029eb29a16d963b39dda20a2a0cfdad0f7/fla/ops/delta_rule/naive.py#L12-L37",
            "blob/main/fla/ops/delta_rule/naive.py",
            "ghim commit",
        ),
        ('url: "https://arxiv.org/abs/2406.06484"', 'url: "https://example.com/paper"', "arxiv"),
        ("  - level: 5\n", "  - level: 4\n", "5 bậc"),
        ("domain: ai", "domain: crypto", "domain"),
        ("## Tự cài lại", "## Bài tập", "các mục"),
        (
            "  - ai-ml-foundations/transformer-compute-and-memory",
            "  - ai-ml-foundations/khong-ton-tai",
            "không tồn tại",
        ),
        ("    published: 2024-12-09", "    published: 2019-12-09", "mới nhất xếp trước"),
    ],
)
def test_lint_bat_loi(pack_dir, old, new, message):
    edit(pack_dir / GOOD.name, old, new)
    with pytest.raises(LintError, match=message):
        deepdives.load_all_deepdives(pack_dir)


def test_thieu_loi_giai_va_loi_giai_mo_coi(pack_dir):
    (pack_dir / "linear-attention-delta-rule_solution.py").unlink()
    with pytest.raises(LintError, match="thiếu"):
        deepdives.load_all_deepdives(pack_dir)
    (pack_dir / "linear-attention-delta-rule_solution.py").write_text(
        "print(1)\n", encoding="utf-8"
    )
    (pack_dir / "mo-coi_solution.py").write_text("print(1)\n", encoding="utf-8")
    with pytest.raises(LintError, match="không có gói"):
        deepdives.load_all_deepdives(pack_dir)


def test_loi_giai_hong_bi_bao_loi(pack_dir):
    (pack_dir / "linear-attention-delta-rule_solution.py").write_text(
        "assert 1 == 2, 'sai'\n", encoding="utf-8"
    )
    (dive,) = deepdives.load_all_deepdives(pack_dir)
    ok, out = deepdives.run_solution(dive)
    assert not ok and "sai" in out


def test_verify_sources_gom_ca_link_trong_goi():
    from crawler.verify_sources import collect

    per_place, urls = collect()
    assert "deepdives/linear-attention-delta-rule" in per_place
    assert any("fla-org/flash-linear-attention/blob/39f2d40" in u for u in urls)
    assert "https://arxiv.org/abs/2406.06484" in urls
