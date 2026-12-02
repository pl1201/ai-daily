"""Thư viện alpha (ADR-0007): front-matter, lint, dấu vân tay. `python -m crawler.alphas` lint và so dấu vân tay đã commit.

Alpha do dự án TỰ viết từ các ý tưởng phổ biến; KHÔNG sao chép công thức của WorldQuant hay bài "101 Formulaic Alphas"
(bản quyền công thức thuộc WorldQuant). Số liệu chỉ để minh họa trên dữ liệu giả. Giải thích: docs/quant.md mục 8.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from crawler import alpha_lab, alpha_ops
from crawler.lessons import LintError, headings, split_front_matter
from crawler.util import setup_console

ROOT = Path(__file__).resolve().parent.parent
ALPHAS_DIR = ROOT / "quant" / "alphas"
FINGERPRINTS = "_fingerprints.json"
OPERATORS_FILE = "operators.yaml"
REQUIRED_HEADINGS = ("Ý tưởng kinh tế", "Giải nghĩa biểu thức", "Khi nào hỏng")
MAX_VARIANTS = 3  # quy tắc của nhật ký alpha: tối đa 3 biến thể mỗi ý tưởng
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
Family = Literal["reversal", "momentum", "volatility", "gap-intraday", "volume", "liquidity"]
FAMILY_LABEL = {
    "reversal": "Đảo chiều",
    "momentum": "Động lượng",
    "volatility": "Biến động",
    "gap-intraday": "Khe hở và trong ngày",
    "volume": "Khối lượng",
    "liquidity": "Thanh khoản",
}


class Variant(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expression: str = Field(min_length=3)
    note: str = Field(min_length=10)


class Reference(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=10)
    note: str = Field(min_length=10)  # mức liên quan và việc đã/chưa tự đọc
    url: str | None = Field(default=None, pattern=r"^https://")


class AlphaMeta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5, max_length=80)
    family: Family
    expression: str = Field(min_length=3)
    horizon: Literal["ngắn (vài ngày)", "trung (vài tuần)", "dài (vài tháng)"]
    data_category: str = "Giá - khối lượng"
    status: Literal["draft", "reviewed"]
    last_verified: date | None = None
    variants: list[Variant] = Field(default_factory=list)
    references: list[Reference] = Field(default_factory=list)

    @field_validator("variants")
    @classmethod
    def _max_variants(cls, v: list[Variant]) -> list[Variant]:
        if len(v) > MAX_VARIANTS:
            raise ValueError(f"tối đa {MAX_VARIANTS} biến thể mỗi alpha (quy tắc nhật ký alpha)")
        return v

    @model_validator(mode="after")
    def _rules(self):
        if self.status == "reviewed" and not self.last_verified:
            raise ValueError("status: reviewed phải có last_verified")
        return self


class Alpha(BaseModel):
    slug: str
    meta: AlphaMeta
    body: str
    path: Path


def load_alpha(path: Path) -> Alpha:
    slug = path.stem
    data, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    try:
        meta = AlphaMeta.model_validate(data)
    except ValidationError as exc:
        msg = "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors())
        raise LintError(f"{slug}: {msg}") from exc
    if not _SLUG.match(slug):
        raise LintError(f"{slug}: tên file phải là kebab-case")
    found = headings(body)
    if tuple(found) != REQUIRED_HEADINGS:
        raise LintError(
            f"{slug}: các mục `##` phải đúng {list(REQUIRED_HEADINGS)}, đang có {found}"
        )
    panel = alpha_lab.make_panel(1, days=300, assets=30)
    for label, expr in [
        ("expression", meta.expression),
        *[(f"variants[{i}]", v.expression) for i, v in enumerate(meta.variants)],
    ]:
        try:
            alpha_lab.evaluate(expr, panel)
        except alpha_lab.ExpressionError as exc:
            raise LintError(f"{slug}: {label}: {exc}") from exc
        except ValueError as exc:
            raise LintError(f"{slug}: {label}: {exc}") from exc
    return Alpha(slug=slug, meta=meta, body=body, path=path)


def load_all(alphas_dir: Path = ALPHAS_DIR) -> list[Alpha]:
    errors: list[str] = []
    alphas: list[Alpha] = []
    for path in sorted(alphas_dir.glob("[!_]*.md")) if alphas_dir.exists() else []:
        try:
            alphas.append(load_alpha(path))
        except LintError as exc:
            errors.append(str(exc))
    seen: dict[str, str] = {}
    for a in alphas:
        key = re.sub(r"\s+", "", a.meta.expression)
        if key in seen:
            errors.append(f"{a.slug}: trùng biểu thức với {seen[key]}")
        seen[key] = a.slug
    if errors:
        raise LintError("\n".join(errors))
    return alphas


def load_operator_docs(alphas_dir: Path = ALPHAS_DIR) -> list[dict]:
    return yaml.safe_load((alphas_dir / OPERATORS_FILE).read_text(encoding="utf-8"))["operators"]


def check_operator_docs(alphas_dir: Path = ALPHAS_DIR) -> list[str]:
    """Mọi toán tử đã đăng ký phải có giải thích tiếng Việt, và ngược lại."""
    docs = load_operator_docs(alphas_dir)
    names = [d["name"] for d in docs]
    errors = [
        f"toán tử '{n}' chưa có trong {OPERATORS_FILE}"
        for n in alpha_ops.OPERATORS
        if n not in names
    ]
    errors += [
        f"{OPERATORS_FILE}: '{n}' không phải toán tử đã đăng ký"
        for n in names
        if n not in alpha_ops.OPERATORS
    ]
    errors += [
        f"{OPERATORS_FILE}: '{d['name']}' thiếu signature hoặc meaning"
        for d in docs
        if not d.get("signature") or len(d.get("meaning", "")) < 15
    ]
    if len(set(names)) != len(names):
        errors.append(f"{OPERATORS_FILE}: có toán tử trùng tên")
    return errors


def compute(alphas: list[Alpha]) -> dict:
    return alpha_lab.fingerprint({a.slug: a.meta.expression for a in alphas})


def compare(computed: dict, path: Path, tol: float = 1e-3) -> list[str]:
    if not path.exists():
        return [f"thiếu {path.name}: chạy `make alpha-lab ARGS=--write`"]
    saved = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    for slug, now in computed["alphas"].items():
        old = saved.get("alphas", {}).get(slug)
        if old is None:
            errors.append(f"{slug}: chưa có trong {path.name} (chạy lại với --write)")
            continue
        for world in ("null", "planted"):
            for key, value in now[world].items():
                if not math.isclose(old[world][key], value, abs_tol=tol):
                    errors.append(f"{slug}: {world}.{key} đã commit {old[world][key]} ≠ {value}")
    errors += [
        f"{s}: còn trong {path.name} nhưng alpha đã bị xóa"
        for s in saved.get("alphas", {})
        if s not in computed["alphas"]
    ]
    return errors


def main(argv: list[str] | None = None) -> int:
    setup_console()
    ap = argparse.ArgumentParser(description="Lint thư viện alpha và so dấu vân tay")
    ap.add_argument("--write", action="store_true", help=f"ghi {FINGERPRINTS}")
    ap.add_argument("--dir", type=Path, default=ALPHAS_DIR)
    args = ap.parse_args(argv)
    try:
        alphas = load_all(args.dir)
    except LintError as exc:
        print(f"LINT ALPHA LỖI:\n{exc}", file=sys.stderr)
        return 1
    problems = check_operator_docs(args.dir)
    if problems:
        print("\n".join(f"LỖI {p}" for p in problems), file=sys.stderr)
        return 1
    fp = compute(alphas)
    path = args.dir / FINGERPRINTS
    if args.write:
        path.write_text(json.dumps(fp, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Đã ghi {path.name}")
    else:
        stale = compare(fp, path)
        if stale:
            print("\n".join(f"LỖI {s}" for s in stale), file=sys.stderr)
            return 1
    print(
        f"OK: {len(alphas)} alpha ({sum(a.meta.status == 'draft' for a in alphas)} nháp), {len(alpha_ops.OPERATORS)} toán tử."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
