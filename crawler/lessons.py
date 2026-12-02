"""Bài học và thuật ngữ: front-matter, lint, lịch học. Quy tắc: docs/lessons-guide.md.

`python -m crawler.lessons` chạy lint toàn bộ lessons/ và glossary/ (CI gọi lệnh này).
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from crawler.util import setup_console

ROOT = Path(__file__).resolve().parent.parent
LESSONS_DIR = ROOT / "lessons"
GLOSSARY_DIR = ROOT / "glossary"

# Thứ tự cố định: lịch xoay vòng đi theo thứ tự này.
TRACKS = (
    "ai-ml-foundations",
    "llm-engineering",
    "evaluation-stats",
    "inference-optimization",
    "mlops",
    "devops-sre",
    "linux-networking",
)
# Track Quant (ADR-0006): có bài trong lessons/ nhưng KHÔNG vào lịch xoay vòng của bài học hằng ngày.
QUANT_TRACKS = (
    "quant-probability",
    "quant-statistics",
    "quant-finance",
    "quant-brain",
    "quant-interview",
)
ALL_TRACKS = (*TRACKS, *QUANT_TRACKS)
Track = Literal[
    "ai-ml-foundations",
    "llm-engineering",
    "evaluation-stats",
    "inference-optimization",
    "mlops",
    "devops-sre",
    "linux-networking",
    "quant-probability",
    "quant-statistics",
    "quant-finance",
    "quant-brain",
    "quant-interview",
]

# 7 mục trong thân bài (mục 8 "Đọc thêm" được site sinh từ `sources`).
REQUIRED_HEADINGS = (
    "Vì sao cần biết",
    "Trực giác",
    "Cơ chế chi tiết",
    "Ví dụ chạy được",
    "Trong production",
    "Lỗi hay gặp",
    "Câu hỏi phỏng vấn thường gặp",
)
EPOCH = date(2026, 1, 1)  # mốc của lịch xoay vòng
_FRONT = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", re.S)
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3)
    url: str = Field(pattern=r"^https://")
    kind: Literal["official", "paper", "other"]
    published: date | None = None
    note: str | None = None  # một dòng nói vì sao nên đọc (hoặc cảnh báo, ví dụ preprint mới)


class QuizQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    q: str = Field(min_length=10)
    options: list[str] = Field(min_length=3, max_length=5)
    answer: int
    explain: str = Field(min_length=20)

    @model_validator(mode="after")
    def _answer_in_range(self):
        if not 0 <= self.answer < len(self.options):
            raise ValueError(f"answer={self.answer} nằm ngoài {len(self.options)} đáp án")
        if len(set(self.options)) != len(self.options):
            raise ValueError("các đáp án bị trùng")
        return self


class LessonMeta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5)
    track: Track
    order: int = Field(ge=1)
    level: Literal["intermediate", "advanced"]
    prerequisites: list[str] = Field(default_factory=list)
    est_minutes: int = Field(ge=5, le=15)
    tags: list[str] = Field(min_length=1, max_length=8)
    sources: list[Source] = Field(min_length=1)
    quiz: list[QuizQuestion] = Field(min_length=3, max_length=3)
    status: Literal["draft", "reviewed"]
    last_verified: date | None = None

    @property
    def domain(self) -> Literal["ai-ops", "quant"]:
        """Suy ra từ track để không thể mâu thuẫn. Bài `quant` không vào lịch bài hằng ngày."""
        return "quant" if self.track in QUANT_TRACKS else "ai-ops"

    @model_validator(mode="after")
    def _rules(self):
        if self.status == "reviewed" and self.last_verified is None:
            raise ValueError("status: reviewed phải có last_verified")
        if not any(s.kind == "official" for s in self.sources):
            raise ValueError("cần ít nhất một nguồn kind: official (tài liệu chính thức)")
        papers = [s for s in self.sources if s.kind == "paper"]
        if any(p.published is None for p in papers):
            raise ValueError("mọi paper phải có `published` để xếp mới nhất trước")
        dates = [p.published for p in papers]
        if dates != sorted(dates, reverse=True):  # type: ignore[type-var]
            raise ValueError("paper trong sources phải xếp mới nhất trước (published giảm dần)")
        urls = [s.url for s in self.sources]
        if len(set(urls)) != len(urls):
            raise ValueError("sources có URL trùng")
        return self


class TermMeta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    term: str = Field(min_length=2)
    aliases: list[str] = Field(default_factory=list)
    definition: str = Field(min_length=20, max_length=400)
    tags: list[str] = Field(min_length=1)
    sources: list[Source] = Field(min_length=1)
    related_lessons: list[str] = Field(default_factory=list)


class Lesson(BaseModel):
    slug: str  # "<track>/<name>"
    meta: LessonMeta
    body: str
    path: Path


class Term(BaseModel):
    slug: str
    meta: TermMeta
    body: str
    path: Path


class LintError(Exception):
    pass


def split_front_matter(text: str, path: Path) -> tuple[dict, str]:
    m = _FRONT.match(text)
    if not m:
        raise LintError(f"{path.name}: thiếu front-matter '---'")
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as exc:
        raise LintError(f"{path.name}: YAML sai: {exc}") from exc
    if not isinstance(data, dict):
        raise LintError(f"{path.name}: front-matter không phải mapping")
    return data, m.group(2)


def _fmt(exc: ValidationError) -> str:
    return "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors())


def headings(body: str) -> list[str]:
    """Các tiêu đề `## ` (bỏ qua nội dung trong khối code)."""
    out, in_code = [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
        elif not in_code and line.startswith("## "):
            out.append(line[3:].strip())
    return out


def load_lesson(path: Path, lessons_dir: Path = LESSONS_DIR) -> Lesson:
    data, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    rel = path.relative_to(lessons_dir)
    slug = f"{rel.parent.as_posix()}/{rel.stem}"
    try:
        meta = LessonMeta.model_validate(data)
    except ValidationError as exc:
        raise LintError(f"{slug}: {_fmt(exc)}") from exc
    if meta.track != rel.parent.name:
        raise LintError(f"{slug}: track '{meta.track}' không khớp thư mục '{rel.parent.name}'")
    if not _SLUG.match(rel.stem):
        raise LintError(f"{slug}: tên file phải là kebab-case")
    found = headings(body)
    if tuple(found) != REQUIRED_HEADINGS:
        raise LintError(
            f"{slug}: các mục `##` phải đúng thứ tự {list(REQUIRED_HEADINGS)}, đang có {found}"
        )
    return Lesson(slug=slug, meta=meta, body=body, path=path)


def load_term(path: Path) -> Term:
    data, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    try:
        meta = TermMeta.model_validate(data)
    except ValidationError as exc:
        raise LintError(f"glossary/{path.stem}: {_fmt(exc)}") from exc
    if not _SLUG.match(path.stem):
        raise LintError(f"glossary/{path.stem}: tên file phải là kebab-case")
    return Term(slug=path.stem, meta=meta, body=body, path=path)


def load_all(
    lessons_dir: Path = LESSONS_DIR, glossary_dir: Path = GLOSSARY_DIR
) -> tuple[list[Lesson], list[Term]]:
    """Đọc và kiểm tra chéo toàn bộ. Ném LintError với *mọi* lỗi gộp lại."""
    errors: list[str] = []
    lessons: list[Lesson] = []
    terms: list[Term] = []
    for path in sorted(lessons_dir.glob("*/*.md")) if lessons_dir.exists() else []:
        try:
            lessons.append(load_lesson(path, lessons_dir))
        except LintError as exc:
            errors.append(str(exc))
    for path in sorted(glossary_dir.glob("*.md")) if glossary_dir.exists() else []:
        try:
            terms.append(load_term(path))
        except LintError as exc:
            errors.append(str(exc))

    slugs = {lesson.slug for lesson in lessons}
    term_slugs = {t.slug for t in terms}
    seen_order: dict[tuple[str, int], str] = {}
    for lesson in lessons:
        key = (lesson.meta.track, lesson.meta.order)
        if key in seen_order:
            errors.append(f"{lesson.slug}: trùng order {key[1]} với {seen_order[key]}")
        seen_order[key] = lesson.slug
        for pre in lesson.meta.prerequisites:
            if pre not in slugs:
                errors.append(f"{lesson.slug}: prerequisite '{pre}' không tồn tại")
            elif pre == lesson.slug:
                errors.append(f"{lesson.slug}: tự tham chiếu chính mình")
    errors += _cycle_errors(lessons)
    for term in terms:
        for ref in term.meta.related_lessons:
            if ref not in slugs:
                errors.append(f"glossary/{term.slug}: related_lesson '{ref}' không tồn tại")
    for lesson in lessons:
        for ref in re.findall(r"\]\(/glossary/([a-z0-9-]+)\)", lesson.body):
            if ref not in term_slugs:
                errors.append(f"{lesson.slug}: link tới thuật ngữ '{ref}' không tồn tại")
    if errors:
        raise LintError("\n".join(errors))
    return lessons, terms


def _cycle_errors(lessons: list[Lesson]) -> list[str]:
    graph = {lesson.slug: lesson.meta.prerequisites for lesson in lessons}
    errors, state = [], {}

    def visit(node: str, trail: list[str]) -> None:
        if state.get(node) == 2 or node not in graph:
            return
        if state.get(node) == 1:
            errors.append("vòng lặp prerequisite: " + " -> ".join([*trail, node]))
            return
        state[node] = 1
        for nxt in graph[node]:
            visit(nxt, [*trail, node])
        state[node] = 2

    for node in graph:
        visit(node, [])
    return errors


# --------------------------------------------------------------------------- lịch học


def schedule(lessons: list[Lesson], day: date, tracks: list[str] | None = None) -> str | None:
    """Slug bài của ngày `day`: xoay vòng giữa các track có bài, mỗi track đi lần lượt theo `order`.

    `tracks` (tùy chọn) giới hạn vào các track ưu tiên. Thuật toán PHẢI giống site/src/lib/schedule.ts;
    test đối chiếu cả hai bằng tests/golden/schedule.json.
    """
    by_track: dict[str, list[Lesson]] = {}
    for lesson in sorted(lessons, key=lambda lsn: lsn.meta.order):
        by_track.setdefault(lesson.meta.track, []).append(lesson)
    active = [t for t in TRACKS if t in by_track and (not tracks or t in tracks)]
    if not active:
        return None
    n = (day - EPOCH).days
    track = active[n % len(active)]
    pool = by_track[track]
    return pool[(n // len(active)) % len(pool)].slug


def main() -> int:
    setup_console()
    try:
        lessons, terms = load_all()
    except LintError as exc:
        print(f"LINT LỖI:\n{exc}", file=sys.stderr)
        return 1
    by_track: dict[str, int] = {}
    for lesson in lessons:
        by_track[lesson.meta.track] = by_track.get(lesson.meta.track, 0) + 1
    drafts = sum(1 for lesson in lessons if lesson.meta.status == "draft")
    print(f"OK: {len(lessons)} bài ({drafts} nháp), {len(terms)} thuật ngữ. Theo track: {by_track}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
