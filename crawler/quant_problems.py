"""Bài xác suất Quant: front-matter, lint, nạp. `python -m crawler.quant_problems` lint toàn bộ quant/problems/.

Định dạng và quy tắc: docs/quant.md mục 4. Mô phỏng kiểm chứng đáp án: crawler/quant_sim.py.
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from crawler.lessons import LintError, headings, split_front_matter
from crawler.util import setup_console

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS_DIR = ROOT / "quant" / "problems"
REQUIRED_HEADINGS = ("Đề", "Gợi ý", "Lời giải")
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Bản quyền: chỉ được ghi "cùng dạng với chương X của sách Y", không chép đề (QUANT.md mục 3.2).
_SIMILAR = re.compile(r"^cùng dạng với chương .{1,40} của sách .{1,80}$", re.I)
Topic = Literal[
    "conditional-bayes",
    "indicator-expectation",
    "order-statistics",
    "random-walk",
    "martingale",
    "markov-chain",
    "brainteaser",
    "statistics",
]


class ProblemMeta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5, max_length=90)
    topic: Topic
    difficulty: int = Field(ge=1, le=5)
    target_minutes: int = Field(ge=2, le=30)
    answer_value: float
    answer_expr: str = Field(min_length=1, max_length=60)
    status: Literal["draft", "reviewed"]
    sim_exempt: str | None = Field(default=None, min_length=15)  # lý do không mô phỏng được
    similar_to: str | None = None
    last_verified: date | None = None

    @model_validator(mode="after")
    def _rules(self):
        if self.status == "reviewed" and self.last_verified is None:
            raise ValueError("status: reviewed phải có last_verified")
        if self.similar_to is not None and not _SIMILAR.match(self.similar_to.strip()):
            raise ValueError("similar_to chỉ được ghi dạng 'cùng dạng với chương X của sách Y'")
        return self


class Problem(BaseModel):
    slug: str
    meta: ProblemMeta
    body: str
    path: Path

    @property
    def sim_path(self) -> Path:
        return self.path.with_name(f"{self.slug}_sim.py")


def load_problem(path: Path) -> Problem:
    slug = path.stem
    data, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    try:
        meta = ProblemMeta.model_validate(data)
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
    parts = re.split(r"^## .*$", body, flags=re.M)[1:]
    for name, text in zip(REQUIRED_HEADINGS, parts, strict=True):
        if len(text.strip()) < (40 if name == "Đề" else 20):
            raise LintError(f"{slug}: mục '{name}' quá ngắn")
    problem = Problem(slug=slug, meta=meta, body=body, path=path)
    has_sim = problem.sim_path.exists()
    if has_sim and meta.sim_exempt:
        raise LintError(f"{slug}: có {problem.sim_path.name} thì không được ghi sim_exempt")
    if not has_sim and not meta.sim_exempt:
        raise LintError(
            f"{slug}: thiếu {problem.sim_path.name}; nếu không mô phỏng được, ghi lý do ở sim_exempt"
        )
    return problem


def load_all(problems_dir: Path = PROBLEMS_DIR) -> list[Problem]:
    """Đọc và kiểm tra toàn bộ. Ném LintError với *mọi* lỗi gộp lại."""
    errors: list[str] = []
    problems: list[Problem] = []
    files = sorted(problems_dir.glob("[!_]*.md")) if problems_dir.exists() else []
    for path in files:
        try:
            problems.append(load_problem(path))
        except LintError as exc:
            errors.append(str(exc))
    stems = {f.stem for f in files}
    if problems_dir.exists():
        for sim in sorted(problems_dir.glob("*_sim.py")):
            if sim.name.removesuffix("_sim.py") not in stems:
                errors.append(f"{sim.name}: không có file đề .md tương ứng")
    titles: dict[str, str] = {}
    for p in problems:
        key = re.sub(r"\W+", " ", p.meta.title.lower()).strip()
        if key in titles:
            errors.append(f"{p.slug}: trùng tiêu đề với {titles[key]}")
        titles[key] = p.slug
    if errors:
        raise LintError("\n".join(errors))
    return problems


def main() -> int:
    setup_console()
    try:
        problems = load_all()
    except LintError as exc:
        print(f"LINT BÀI XÁC SUẤT LỖI:\n{exc}", file=sys.stderr)
        return 1
    by_topic: dict[str, int] = {}
    for p in problems:
        by_topic[p.meta.topic] = by_topic.get(p.meta.topic, 0) + 1
    drafts = sum(1 for p in problems if p.meta.status == "draft")
    exempt = sum(1 for p in problems if p.meta.sim_exempt)
    print(
        f"OK: {len(problems)} bài xác suất ({drafts} nháp, {exempt} miễn mô phỏng). Theo chủ đề: {by_topic}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
