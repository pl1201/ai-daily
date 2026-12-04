"""Gói "Đào sâu" (ADR-0009): front-matter, lint, chạy lời giải mẫu. `python -m crawler.deepdives` (= `make deepdive-lint`).

Mỗi gói: `deepdives/<slug>.md` + `deepdives/<slug>_solution.py`. Lời giải mẫu tự kiểm bằng assert và phải chạy được
trên CPU. Link mã nguồn phải ghim vào một commit (40 ký tự hex) để số dòng trong câu hỏi không lệch.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from crawler.lessons import LESSONS_DIR, LintError, Source, headings, load_all, split_front_matter
from crawler.util import setup_console

ROOT = Path(__file__).resolve().parent.parent
DEEPDIVES_DIR = ROOT / "deepdives"
REQUIRED_HEADINGS = ("Bản đồ", "Tự cài lại", "Gợi ý viết bài")
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_PINNED = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/blob/[0-9a-f]{40}/")


class Paper(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=10)
    url: str = Field(pattern=r"^https://arxiv\.org/abs/\d{4}\.\d{4,5}$")
    published: date
    authors: str = Field(min_length=3)


class CodeRef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5)
    url: str
    note: str = Field(min_length=10)
    questions: list[str] = Field(min_length=1, max_length=6)

    @model_validator(mode="after")
    def _pinned(self):
        if not _PINNED.match(self.url):
            raise ValueError(f"link mã phải ghim commit đầy đủ 40 ký tự: {self.url}")
        return self


class Rung(BaseModel):
    model_config = ConfigDict(extra="forbid")

    level: int = Field(ge=1, le=5)
    question: str = Field(min_length=15)
    done_when: str = Field(min_length=15)


class DeepDiveMeta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=10)
    domain: Literal["ai", "quant"]
    level: Literal["intermediate", "advanced"]
    weeks: int = Field(ge=2, le=3)
    status: Literal["draft", "reviewed"]
    last_verified: date | None = None
    outcome: str = Field(min_length=30)
    prerequisites: list[str] = Field(default_factory=list)
    paper: Paper
    related: list[Source] = Field(default_factory=list)
    code: list[CodeRef] = Field(min_length=1)
    ladder: list[Rung]

    @model_validator(mode="after")
    def _rules(self):
        if [r.level for r in self.ladder] != [1, 2, 3, 4, 5]:
            raise ValueError("ladder phải có đúng 5 bậc, theo thứ tự 1-5")
        if self.status == "reviewed" and self.last_verified is None:
            raise ValueError("status: reviewed phải có last_verified")
        papers = [s for s in self.related if s.kind == "paper"]
        if any(p.published is None for p in papers):
            raise ValueError("paper trong related phải có published")
        dates = [p.published for p in papers]
        if dates != sorted(dates, reverse=True):  # type: ignore[type-var]
            raise ValueError("related: paper mới nhất xếp trước")
        return self


class DeepDive(BaseModel):
    slug: str
    meta: DeepDiveMeta
    body: str
    path: Path

    @property
    def solution(self) -> Path:
        return self.path.with_name(f"{self.slug}_solution.py")


def load_deepdive(path: Path) -> DeepDive:
    slug = path.stem
    data, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    try:
        meta = DeepDiveMeta.model_validate(data)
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
    dive = DeepDive(slug=slug, meta=meta, body=body, path=path)
    if not dive.solution.exists():
        raise LintError(f"{slug}: thiếu {dive.solution.name}")
    return dive


def load_all_deepdives(
    directory: Path = DEEPDIVES_DIR, lessons_dir: Path = LESSONS_DIR
) -> list[DeepDive]:
    errors: list[str] = []
    dives: list[DeepDive] = []
    for path in sorted(directory.glob("[!_]*.md")) if directory.exists() else []:
        try:
            dives.append(load_deepdive(path))
        except LintError as exc:
            errors.append(str(exc))
    lesson_slugs = {lsn.slug for lsn in load_all(lessons_dir)[0]} if lessons_dir.exists() else set()
    for d in dives:
        for pre in d.meta.prerequisites:
            if pre not in lesson_slugs:
                errors.append(f"{d.slug}: bài học tiên quyết '{pre}' không tồn tại")
    if directory.exists():
        stems = {p.stem for p in directory.glob("[!_]*.md")}
        for sol in directory.glob("*_solution.py"):
            if sol.name.removesuffix("_solution.py") not in stems:
                errors.append(f"{sol.name}: không có gói .md tương ứng")
    if errors:
        raise LintError("\n".join(errors))
    return dives


def run_solution(dive: DeepDive, timeout: int = 300) -> tuple[bool, str]:
    done = subprocess.run(
        [sys.executable, str(dive.solution)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
        env={**__import__("os").environ, "PYTHONUTF8": "1"},
        check=False,
    )
    return done.returncode == 0, (done.stdout + done.stderr).strip()


def main(argv: list[str] | None = None) -> int:
    setup_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-run", action="store_true", help="chỉ lint, không chạy lời giải mẫu")
    args = ap.parse_args(argv)
    try:
        dives = load_all_deepdives()
    except LintError as exc:
        print(f"LINT ĐÀO SÂU LỖI:\n{exc}", file=sys.stderr)
        return 1
    failed = 0
    if not args.no_run:
        for d in dives:
            ok, out = run_solution(d)
            print(f"{'OK ' if ok else 'LỖI'} {d.slug}_solution.py")
            if not ok:
                failed += 1
                print(out[-800:], file=sys.stderr)
    print(
        f"{len(dives)} gói đào sâu ({sum(d.meta.status == 'draft' for d in dives)} nháp); {failed} lời giải lỗi."
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
