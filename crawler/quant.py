"""Lộ trình Quant: đọc `quant/plan.yaml`, tính việc tối nay, giai đoạn, mốc gần nhất.

Thuật toán PHẢI giống `site/src/lib/quant-plan.ts`; test đối chiếu cả hai bằng
`tests/golden/quant_plan.json` (sinh lại bằng `python -m crawler.quant --golden`).
Giải thích: docs/quant.md. `python -m crawler.quant` kiểm tra plan.yaml.
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from crawler.util import setup_console

ROOT = Path(__file__).resolve().parent.parent
PLAN_PATH = ROOT / "quant" / "plan.yaml"
GOLDEN_PATH = ROOT / "tests" / "golden" / "quant_plan.json"
Date = date  # Milestone có trường tên `date`, nên cần bí danh cho kiểu
WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


class Phase(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str = Field(pattern=r"^[a-z0-9-]+$")
    name: str
    from_: date = Field(alias="from")
    to: date
    focus: str


class Targets(BaseModel):
    model_config = ConfigDict(extra="forbid")

    probability_problems: int | None = Field(default=None, ge=1)
    alpha_passed: int | None = Field(default=None, ge=1)
    data_categories: int | None = Field(default=None, ge=1)


class Milestone(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: Date | None  # None: chưa có lịch (ví dụ IQC), bị bỏ qua khi tính "mốc gần nhất"
    title: str
    targets: Targets = Field(default_factory=Targets)


class Weekday(BaseModel):
    model_config = ConfigDict(extra="forbid")

    focus: str
    items: list[str] = Field(min_length=1)
    minutes: int = Field(ge=15, le=240)


class Month(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^\d{4}-\d{2}$")
    checklist: list[str] = Field(default_factory=list)


TOPICS = (
    "conditional-bayes",
    "indicator-expectation",
    "order-statistics",
    "random-walk",
    "martingale",
    "markov-chain",
    "brainteaser",
    "statistics",
)


class Mock(BaseModel):
    model_config = ConfigDict(extra="forbid")

    minutes: int = Field(ge=5, le=180)
    questions: int = Field(ge=1, le=30)
    target_score: int = Field(ge=1)
    target_from: Date
    topic_weights: dict[str, float]
    wrong_boost: float = Field(ge=1)
    due_boost: float = Field(ge=1)
    unseen_boost: float = Field(ge=1)

    @model_validator(mode="after")
    def _rules(self):
        if self.target_score > self.questions:
            raise ValueError("target_score không được lớn hơn số câu")
        if set(self.topic_weights) != set(TOPICS):
            raise ValueError(f"topic_weights phải có đúng các chủ đề {list(TOPICS)}")
        if any(w <= 0 for w in self.topic_weights.values()):
            raise ValueError("topic_weights phải dương")
        return self


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start: date
    end: date
    phases: list[Phase] = Field(min_length=1)
    milestones: list[Milestone]
    mock: Mock
    weekly: dict[Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun"], Weekday]
    months: list[Month]

    @model_validator(mode="after")
    def _rules(self):
        if self.end <= self.start:
            raise ValueError("end phải sau start")
        if set(self.weekly) != set(WEEKDAYS):
            raise ValueError("weekly phải có đủ mon..sun")
        phases = self.phases
        if phases[0].from_ != self.start or phases[-1].to != self.end:
            raise ValueError("phases phải phủ từ start đến end")
        for p in phases:
            if p.to < p.from_:
                raise ValueError(f"giai đoạn {p.id}: to < from")
        for a, b in zip(phases, phases[1:], strict=False):
            if b.from_ != a.to + timedelta(days=1):
                raise ValueError(f"giai đoạn {a.id} và {b.id} phải liền nhau, không hở không chồng")
        for m in self.milestones:
            if m.date is not None and not self.start <= m.date <= self.end:
                raise ValueError(f"mốc '{m.title}' ({m.date}) nằm ngoài lộ trình")
        ids = [m.id for m in self.months]
        if len(set(ids)) != len(ids):
            raise ValueError("months có id trùng")
        return self


def load_plan(path: Path = PLAN_PATH) -> Plan:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    try:
        return Plan.model_validate(raw)
    except ValidationError as exc:
        msg = "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors())
        raise ValueError(f"{path.name}: {msg}") from exc


# --------------------------------------------------------------------------- tính toán


def state(plan: Plan, day: date) -> Literal["before", "active", "after"]:
    if day < plan.start:
        return "before"
    return "after" if day > plan.end else "active"


def weekday_key(day: date) -> str:
    return WEEKDAYS[day.weekday()]


def today_tasks(plan: Plan, day: date) -> Weekday | None:
    """Việc của tối nay: tuần mẫu của thứ hiện tại; ngoài lộ trình thì None."""
    return plan.weekly[weekday_key(day)] if state(plan, day) == "active" else None  # type: ignore[index]


def current_phase(plan: Plan, day: date) -> Phase | None:
    if state(plan, day) != "active":
        return None
    return next(p for p in plan.phases if p.from_ <= day <= p.to)


def next_milestone(plan: Plan, day: date) -> Milestone | None:
    """Mốc có ngày >= hôm nay, sớm nhất. Mốc chưa có ngày bị bỏ qua. Cùng ngày thì mốc khai báo trước."""
    dated = [m for m in plan.milestones if m.date is not None and m.date >= day]
    return min(dated, key=lambda m: m.date) if dated else None  # type: ignore[arg-type, return-value]


def days_until(target: date, day: date) -> int:
    return (target - day).days


def snapshot(plan: Plan, day: date) -> dict:
    """Bản tóm tắt dùng cho golden và tin Telegram."""
    tasks, phase, nxt = today_tasks(plan, day), current_phase(plan, day), next_milestone(plan, day)
    return {
        "day": day.isoformat(),
        "state": state(plan, day),
        "weekday": weekday_key(day),
        "focus": tasks.focus if tasks else None,
        "phase": phase.id if phase else None,
        "next_milestone": nxt.title if nxt else None,
        "next_milestone_date": nxt.date.isoformat() if nxt and nxt.date else None,
        "days_to_next": days_until(nxt.date, day) if nxt and nxt.date else None,
    }


# --------------------------------------------------------------------------- bài của ngày


def problem_of_day(slugs: list[str], plan: Plan, day: date) -> str | None:
    """Bài xác suất của ngày: xoay vòng theo slug đã sắp, tính từ ngày bắt đầu lộ trình.

    PHẢI giống `problemOfDay` trong site/src/lib/quant-plan.ts (đối chiếu bằng golden).
    """
    if not slugs:
        return None
    ordered = sorted(slugs)
    return ordered[((day - plan.start).days % len(ordered))]


GOLDEN_DAYS = [
    "2026-11-22",  # trước lộ trình
    "2026-11-23",  # ngày đầu
    "2026-12-02",
    "2026-12-19",
    "2026-12-20",  # đúng ngày mốc
    "2026-12-21",
    "2027-01-22",  # ngày cuối giai đoạn 1
    "2027-01-23",  # ngày đầu giai đoạn 2
    "2027-03-14",
    "2027-03-23",
    "2027-05-22",
    "2027-05-23",  # ngày cuối
    "2027-05-24",  # sau lộ trình
]
GOLDEN_SLUGS = ["b-bai-2", "a-bai-1", "c-bai-3", "d-bai-4", "e-bai-5"]


def golden(plan: Plan) -> dict:
    days = [date.fromisoformat(d) for d in GOLDEN_DAYS]
    return {
        "slugs": GOLDEN_SLUGS,
        "cases": [
            {**snapshot(plan, d), "problem": problem_of_day(GOLDEN_SLUGS, plan, d)} for d in days
        ],
    }


def main(argv: list[str] | None = None) -> int:
    setup_console()
    args = sys.argv[1:] if argv is None else argv
    try:
        plan = load_plan()
    except (ValueError, OSError) as exc:
        print(f"LỖI plan.yaml: {exc}", file=sys.stderr)
        return 1
    if "--golden" in args:
        GOLDEN_PATH.write_text(
            json.dumps(golden(plan), indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"Đã ghi {GOLDEN_PATH.relative_to(ROOT)}")
        return 0
    dated = sum(1 for m in plan.milestones if m.date)
    print(
        f"OK: {plan.start} → {plan.end}, {len(plan.phases)} giai đoạn, "
        f"{dated}/{len(plan.milestones)} mốc có ngày, {len(plan.months)} tháng."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
