"""Mục Quant: lộ trình, bài xác suất, mô phỏng. Không gọi mạng."""

import json
import math
import subprocess
from datetime import date
from pathlib import Path

import pytest
import yaml

from crawler import quant, quant_problems, quant_sim
from crawler.lessons import LintError

ROOT = Path(__file__).resolve().parent.parent
PLAN_YAML = ROOT / "quant" / "plan.yaml"


@pytest.fixture(scope="module")
def plan() -> quant.Plan:
    return quant.load_plan()


def plan_dict() -> dict:
    return yaml.safe_load(PLAN_YAML.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ plan


def test_plan_hop_le_va_dung_cac_moc_da_chot(plan):
    assert (plan.start, plan.end) == (date(2026, 11, 23), date(2027, 5, 23))
    assert [m.date for m in plan.milestones if m.date] == [
        date(2026, 12, 20),
        date(2027, 1, 17),
        date(2027, 3, 14),
        date(2027, 5, 23),
    ]
    assert any(m.date is None for m in plan.milestones), "ngày IQC để trống cho chủ dự án điền"
    first = plan.milestones[0]
    assert first.targets.probability_problems == 60 and first.targets.alpha_passed == 1
    assert plan.milestones[1].targets.data_categories == 3
    assert [p.id for p in plan.phases] == ["nen-tang", "do-ben", "iqc"]
    assert plan.weekly["mon"].focus == plan.weekly["wed"].focus == "Xác suất và thống kê"
    assert plan.weekly["tue"].focus == plan.weekly["thu"].focus == "Alpha trên BRAIN"
    assert plan.weekly["sat"].minutes == 120
    assert all(m.checklist == [] for m in plan.months), "checklist để trống cho người dùng điền"


def test_viec_toi_nay_va_giai_doan_o_hai_dau_lo_trinh(plan):
    first, last = date(2026, 11, 23), date(2027, 5, 23)
    assert quant.today_tasks(plan, first).focus == "Xác suất và thống kê"  # thứ Hai
    assert quant.current_phase(plan, first).id == "nen-tang"
    assert quant.current_phase(plan, last).id == "iqc"
    assert quant.today_tasks(plan, last).focus == "Ôn lại tuần"  # Chủ nhật
    assert quant.today_tasks(plan, date(2026, 11, 22)) is None
    assert quant.today_tasks(plan, date(2027, 5, 24)) is None
    assert quant.state(plan, date(2026, 11, 22)) == "before"
    assert quant.state(plan, date(2027, 5, 24)) == "after"


def test_moc_gan_nhat(plan):
    assert quant.next_milestone(plan, date(2026, 12, 20)).date == date(2026, 12, 20)
    assert quant.next_milestone(plan, date(2026, 12, 21)).date == date(2027, 1, 17)
    assert quant.next_milestone(plan, date(2027, 5, 24)) is None
    assert quant.days_until(date(2026, 12, 20), date(2026, 12, 2)) == 18


def test_golden_khop_ma_python(plan):
    expected = json.loads((ROOT / "tests" / "golden" / "quant_plan.json").read_text("utf-8"))
    assert expected == json.loads(json.dumps(quant.golden(plan))), (
        "golden cũ: chạy `uv run python -m crawler.quant --golden` rồi chạy lại test của site"
    )


def test_bai_cua_ngay_xoay_vong(plan):
    assert quant.problem_of_day([], plan, date(2026, 12, 2)) is None
    slugs = ["b", "a", "c"]
    assert [quant.problem_of_day(slugs, plan, date(2026, 11, 23 + i)) for i in range(4)] == [
        "a",
        "b",
        "c",
        "a",
    ]
    assert quant.problem_of_day(slugs, plan, date(2026, 11, 22)) == "c"  # trước ngày bắt đầu


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda d: d["phases"][1].update({"from": date(2027, 2, 1)}), "liền nhau"),
        (lambda d: d["phases"][-1].update({"to": date(2027, 6, 1)}), "phủ từ start đến end"),
        (lambda d: d["milestones"][0].update({"date": date(2030, 1, 1)}), "ngoài lộ trình"),
        (lambda d: d["weekly"].pop("sun"), "mon..sun"),
        (lambda d: d["mock"].update({"target_score": 11}), "target_score"),
        (lambda d: d["mock"]["topic_weights"].pop("martingale"), "topic_weights"),
        (lambda d: d["months"].append({"id": "2026-11", "checklist": []}), "id trùng"),
    ],
)
def test_plan_sai_bi_tu_choi(tmp_path, mutate, message):
    data = plan_dict()
    mutate(data)
    path = tmp_path / "plan.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        quant.load_plan(path)


# ------------------------------------------------------------------ bài xác suất

GOOD_BODY = """
## Đề

Một đề bài đủ dài để vượt qua kiểm tra độ dài tối thiểu của mục đề trong bài xác suất.

## Gợi ý

Một gợi ý đủ dài để hợp lệ.

## Lời giải

Một lời giải đủ dài để hợp lệ.
"""
SIM = """
import numpy as np

def simulate(rng, n):
    x = rng.random(n) < 0.25
    p = x.mean()
    return float(p), float(np.sqrt(p * (1 - p) / n))
"""


def write_problem(root: Path, slug="bai-thu", *, sim: str | None = SIM, front="", body=GOOD_BODY):
    root.mkdir(parents=True, exist_ok=True)
    meta = f"""---
title: "Bài thử nghiệm {slug}"
topic: brainteaser
difficulty: 2
target_minutes: 5
answer_value: 0.25
answer_expr: "1/4"
status: draft
{front}---
"""
    (root / f"{slug}.md").write_text(meta + body, encoding="utf-8")
    if sim is not None:
        (root / f"{slug}_sim.py").write_text(sim, encoding="utf-8")
    return root


def test_lint_bai_hop_le(tmp_path):
    problems = quant_problems.load_all(write_problem(tmp_path))
    assert [p.slug for p in problems] == ["bai-thu"]


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"sim": None}, "thiếu bai-thu_sim.py"),
        (
            {"front": 'sim_exempt: "chứng minh thuần túy nên không mô phỏng"\n'},
            "không được ghi sim_exempt",
        ),
        ({"body": GOOD_BODY.replace("## Gợi ý", "## Mẹo")}, "các mục"),
        ({"body": GOOD_BODY.replace("Một lời giải đủ dài để hợp lệ.", "Ngắn")}, "quá ngắn"),
        ({"front": 'similar_to: "chép nguyên đề từ sách"\n'}, "cùng dạng với chương"),
        ({"front": "status: reviewed\n"}, "last_verified"),
    ],
)
def test_lint_bai_sai(tmp_path, kwargs, message):
    root = write_problem(tmp_path, **kwargs)
    if "status: reviewed" in kwargs.get("front", ""):  # ghi đè status trong front-matter
        text = (root / "bai-thu.md").read_text(encoding="utf-8").replace("status: draft\n", "", 1)
        (root / "bai-thu.md").write_text(text, encoding="utf-8")
    with pytest.raises(LintError, match=message):
        quant_problems.load_all(root)


def test_lint_cho_phep_similar_to_dung_dang_va_sim_exempt(tmp_path):
    write_problem(
        tmp_path,
        sim=None,
        front='sim_exempt: "chứng minh thuần túy, không có đại lượng ngẫu nhiên"\n'
        'similar_to: "Cùng dạng với chương 3 của sách Một Cuốn Sách"\n',
    )
    assert quant_problems.load_all(tmp_path)[0].meta.sim_exempt


def test_lint_script_mo_coi_va_trung_tieu_de(tmp_path):
    write_problem(tmp_path)
    (tmp_path / "ma-coi_sim.py").write_text(SIM, encoding="utf-8")
    with pytest.raises(LintError, match="không có file đề"):
        quant_problems.load_all(tmp_path)
    (tmp_path / "ma-coi_sim.py").unlink()
    write_problem(tmp_path, "bai-thu-hai")
    text = (
        (tmp_path / "bai-thu-hai.md")
        .read_text(encoding="utf-8")
        .replace("Bài thử nghiệm bai-thu-hai", "Bài thử nghiệm bai-thu")
    )
    (tmp_path / "bai-thu-hai.md").write_text(text, encoding="utf-8")
    with pytest.raises(LintError, match="trùng tiêu đề"):
        quant_problems.load_all(tmp_path)


# ------------------------------------------------------------------ mô phỏng


def test_judge_nguong_thong_ke_va_do_chinh_xac():
    assert quant_sim.judge(0.5, 0.5, 0.001)[1] == ""
    z, why = quant_sim.judge(0.5, 0.505, 0.001)  # lệch 5 sai số chuẩn
    assert z == pytest.approx(5) and "lệch" in why
    assert quant_sim.judge(0.5, 0.5039, 0.001)[1] == ""  # 3,9 sai số chuẩn vẫn qua
    assert (
        "quá thô" in quant_sim.judge(0.5, 0.5, 0.05)[1]
    )  # sai số chuẩn 10% đáp án: mô phỏng vô nghĩa
    assert quant_sim.judge(0.0, 0.001, 0.001)[1] == ""  # đáp án 0: dùng ngưỡng tuyệt đối
    assert quant_sim.judge(1.0, math.nan, 0.01)[1] != ""
    assert quant_sim.judge(1.0, 1.0, 0.0)[1] == ""
    assert quant_sim.judge(1.0, 1.1, 0.0)[1] != ""


def test_seed_co_dinh_theo_slug():
    assert quant_sim.seed_for("a") == quant_sim.seed_for("a") != quant_sim.seed_for("b")


def test_chay_mo_phong_dat_va_bat_duoc_dap_an_sai(tmp_path):
    root = write_problem(tmp_path)
    (r,) = quant_sim.run_all(quant_problems.load_all(root))
    assert r.ok and abs(r.estimate - 0.25) < 0.01
    # Đổi đáp án 0,25 -> 0,26: sai 4% nhưng mô phỏng 400.000 lần phải bắt được.
    text = (root / "bai-thu.md").read_text(encoding="utf-8").replace("0.25", "0.26", 1)
    (root / "bai-thu.md").write_text(text, encoding="utf-8")
    (bad,) = quant_sim.run_all(quant_problems.load_all(root))
    assert not bad.ok and "lệch" in bad.problem


def test_script_hong_khong_lam_dung_ca_luot(tmp_path):
    root = write_problem(tmp_path, sim="def simulate(rng, n):\n    raise RuntimeError('hỏng')\n")
    (r,) = quant_sim.run_all(quant_problems.load_all(root))
    assert not r.ok and "script lỗi" in r.problem


def test_ket_qua_da_commit_cu_bi_phat_hien(tmp_path):
    root = write_problem(tmp_path)
    problems = quant_problems.load_all(root)
    results = quant_sim.run_all(problems)
    path = root / quant_sim.RESULTS_NAME
    assert "thiếu" in quant_sim.compare_committed(results, problems, path)[0]
    path.write_text(json.dumps(quant_sim.results_payload(results)), encoding="utf-8")
    assert quant_sim.compare_committed(results, problems, path) == []
    stale = json.loads(path.read_text(encoding="utf-8"))
    stale["problems"]["bai-thu"]["answer"] = 0.3
    path.write_text(json.dumps(stale), encoding="utf-8")
    assert "đáp án đổi" in quant_sim.compare_committed(results, problems, path)[0]
    stale["problems"]["bai-da-xoa"] = stale["problems"]["bai-thu"]
    stale["problems"]["bai-thu"]["answer"] = 0.25
    path.write_text(json.dumps(stale), encoding="utf-8")
    assert "đã bị xóa" in quant_sim.compare_committed(results, problems, path)[0]


# ------------------------------------------------------------------ kho bài thật


@pytest.fixture(scope="module")
def real_problems():
    return quant_problems.load_all()


def test_kho_bai_that_du_60_bai_va_phan_bo_chu_de(real_problems):
    assert len(real_problems) >= 60
    topics = {p.meta.topic for p in real_problems}
    assert topics == set(quant.TOPICS), "đủ 8 chủ đề trong QUANT.md mục 3.2"
    assert all(p.meta.status == "draft" for p in real_problems), (
        "bài mới viết luôn để draft (CLAUDE.md)"
    )
    assert all(p.sim_path.exists() or p.meta.sim_exempt for p in real_problems)


def test_toan_bo_mo_phong_khop_dap_an_va_ket_qua_commit(real_problems):
    """Đây là kiểm tra mà CI chạy: mọi script mô phỏng khớp đáp án và `_results.json` còn mới."""
    results = quant_sim.run_all(real_problems)
    bad = [f"{r.slug}: {r.problem}" for r in results if not r.ok]
    assert not bad, "\n".join(bad)
    stale = quant_sim.compare_committed(
        results, real_problems, quant_problems.PROBLEMS_DIR / "_results.json"
    )
    assert not stale, "\n".join(stale)


def test_de_viet_moi_khong_chep_sach(real_problems):
    """Không bài nào ghi tên sách có bản quyền dưới dạng chép đề; `similar_to` nếu có phải đúng dạng."""
    for p in real_problems:
        assert p.meta.similar_to is None or p.meta.similar_to.lower().startswith(
            "cùng dạng với chương"
        )


def test_nhat_ky_alpha_khong_bao_gio_vao_repo():
    """File export của mục Quant đặt trong private/ phải bị git bỏ qua (repo là public)."""
    assert "private/" in (ROOT / ".gitignore").read_text(encoding="utf-8")
    for name in ("private/quant-2026-12-02.json", "private/nhat-ky-alpha.csv"):
        done = subprocess.run(["git", "check-ignore", "-q", name], cwd=ROOT, check=False)
        assert done.returncode == 0, f"{name} chưa bị gitignore"
