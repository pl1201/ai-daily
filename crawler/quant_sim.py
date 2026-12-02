"""Chạy script mô phỏng Monte Carlo của bài xác suất và so với đáp án: `make verify-problems`.

Hợp đồng của `quant/problems/<slug>_sim.py`:

    N = 400_000                     # tùy chọn: số lần mô phỏng (mặc định DEFAULT_N)
    def simulate(rng, n):           # rng: numpy.random.Generator đã gieo seed theo slug
        ...
        return estimate, standard_error

Đạt khi |estimate - answer_value| <= Z_MAX * standard_error và mô phỏng đủ chính xác
(standard_error <= 2% đáp án, hoặc <= 0,005 khi đáp án bằng 0). Seed cố định nên kết quả tái lập.
`--write` ghi quant/problems/_results.json; không có `--write` thì so với bản đã commit (CI dùng cách này).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

import numpy as np

from crawler.lessons import LintError
from crawler.quant_problems import PROBLEMS_DIR, Problem, load_all
from crawler.util import setup_console

Z_MAX = 4.0
DEFAULT_N = 400_000
REL_PRECISION = 0.02
ABS_PRECISION = 0.005
RESULTS_NAME = "_results.json"


@dataclass
class Result:
    slug: str
    n: int
    estimate: float
    se: float
    z: float
    answer: float
    seed: int
    ok: bool
    problem: str = ""  # lý do không đạt (rỗng nếu đạt)


def seed_for(slug: str) -> int:
    return int.from_bytes(hashlib.sha256(slug.encode()).digest()[:8], "big")


def _load_module(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"_quant_sim_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"không nạp được {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def judge(answer: float, estimate: float, se: float) -> tuple[float, str]:
    """Trả (z, lý do không đạt). z = |ước lượng - đáp án| / sai số chuẩn."""
    if not (math.isfinite(estimate) and math.isfinite(se)) or se < 0:
        return math.inf, "mô phỏng trả về giá trị không hợp lệ"
    tol = REL_PRECISION * abs(answer) if answer != 0 else ABS_PRECISION
    if se > tol:
        return (abs(estimate - answer) / se if se > 0 else 0.0), (
            f"mô phỏng quá thô: sai số chuẩn {se:.3g} > {tol:.3g}; tăng N"
        )
    if se == 0:
        return (
            (0.0, "")
            if estimate == answer
            else (math.inf, "sai số chuẩn = 0 nhưng ước lượng khác đáp án")
        )
    z = abs(estimate - answer) / se
    return z, (
        ""
        if z <= Z_MAX
        else f"lệch {z:.1f} sai số chuẩn (ước lượng {estimate:.6g}, đáp án {answer:.6g}); ngưỡng {Z_MAX:g}"
    )


def run_one(problem: Problem) -> Result:
    module = _load_module(problem.sim_path)
    n = int(getattr(module, "N", DEFAULT_N))
    seed = seed_for(problem.slug)
    rng = np.random.default_rng(seed)
    estimate, se = module.simulate(rng, n)
    estimate, se = float(estimate), float(se)
    answer = problem.meta.answer_value
    z, why = judge(answer, estimate, se)
    return Result(problem.slug, n, estimate, se, z, answer, seed, why == "", why)


def run_all(problems: list[Problem], only: set[str] | None = None) -> list[Result]:
    out: list[Result] = []
    for p in problems:
        if p.meta.sim_exempt or (only and p.slug not in only):
            continue
        started = time.monotonic()
        try:
            r = run_one(p)
        except Exception as exc:  # script hỏng là lỗi của bài đó, không dừng cả lượt
            r = Result(
                p.slug,
                0,
                math.nan,
                math.nan,
                math.inf,
                p.meta.answer_value,
                0,
                False,
                f"script lỗi: {exc!r}",
            )
        print(
            f"{'OK ' if r.ok else 'LỖI'} {r.slug:<40} ước lượng {r.estimate:<12.6g} ± {r.se:<9.3g} z={r.z:.2f}  ({time.monotonic() - started:.1f}s)"
        )
        out.append(r)
    return out


def results_payload(results: list[Result]) -> dict:
    def clean(v: float) -> float:
        return round(v, 8) if math.isfinite(v) else 0.0

    return {
        "note": "Sinh bởi `make verify-problems ARGS=--write`. Seed cố định theo slug; CI chạy lại và so sánh.",
        "z_max": Z_MAX,
        "problems": {
            r.slug: {
                "n": r.n,
                "estimate": clean(r.estimate),
                "se": clean(r.se),
                "z": round(r.z, 3) if math.isfinite(r.z) else 0.0,
                "answer": r.answer,
                "ok": r.ok,
            }
            for r in sorted(results, key=lambda x: x.slug)
        },
    }


def compare_committed(results: list[Result], problems: list[Problem], path: Path) -> list[str]:
    """Kết quả đã commit phải còn khớp: đủ bài, cùng đáp án, ước lượng không lệch xa."""
    if not path.exists():
        return [f"thiếu {path.name}: chạy `make verify-problems ARGS=--write`"]
    committed = json.loads(path.read_text(encoding="utf-8")).get("problems", {})
    errors: list[str] = []
    expected = {r.slug: r for r in results}
    for slug, r in expected.items():
        c = committed.get(slug)
        if c is None:
            errors.append(f"{slug}: chưa có trong {path.name} (chạy lại với --write)")
            continue
        if not math.isclose(c["answer"], r.answer, rel_tol=1e-9, abs_tol=1e-12):
            errors.append(
                f"{slug}: đáp án đổi ({c['answer']} → {r.answer}) mà {path.name} chưa cập nhật"
            )
        elif abs(c["estimate"] - r.estimate) > Z_MAX * max(r.se, 1e-12) + 1e-9:
            errors.append(
                f"{slug}: ước lượng đã commit ({c['estimate']}) lệch xa lần chạy này ({r.estimate:.6g})"
            )
    exempt = {p.slug for p in problems if p.meta.sim_exempt}
    for slug in committed:
        if (
            slug not in expected
            and slug not in exempt
            and not any(p.slug == slug for p in problems)
        ):
            errors.append(
                f"{slug}: còn trong {path.name} nhưng bài đã bị xóa (chạy lại với --write)"
            )
    return errors


def main(argv: list[str] | None = None) -> int:
    setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help=f"ghi {RESULTS_NAME}")
    ap.add_argument("--only", nargs="*", help="chỉ chạy các slug này (không so với bản đã commit)")
    ap.add_argument("--dir", type=Path, default=PROBLEMS_DIR)
    args = ap.parse_args(argv)
    try:
        problems = load_all(args.dir)
    except LintError as exc:
        print(f"Lint lỗi, sửa trước:\n{exc}", file=sys.stderr)
        return 2
    results = run_all(problems, set(args.only) if args.only else None)
    failed = [r for r in results if not r.ok]
    for r in failed:
        print(f"LỖI  {r.slug}: {r.problem}", file=sys.stderr)
    exempt = [p.slug for p in problems if p.meta.sim_exempt]
    print(f"{len(results) - len(failed)}/{len(results)} bài đạt; {len(exempt)} bài miễn mô phỏng.")
    if failed:
        return 1
    if args.only:
        return 0
    path = args.dir / RESULTS_NAME
    if args.write:
        path.write_text(
            json.dumps(results_payload(results), indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"Đã ghi {path.name}")
        return 0
    stale = compare_committed(results, problems, path)
    for e in stale:
        print(f"LỖI  {e}", file=sys.stderr)
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())


__all__ = ["Result", "judge", "main", "run_all", "run_one", "seed_for"]
