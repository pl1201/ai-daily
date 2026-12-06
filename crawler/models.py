"""Mô hình dữ liệu. Nguồn sự thật cho schema/*.json (xem docs/data-schema.md)."""

from __future__ import annotations

from datetime import date as Date
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr

SCHEMA_VERSION = 1

Category = Literal["dev_news", "ai_news", "repo", "paper", "quant"]
SECTION_OF_CATEGORY = {
    "dev_news": "dev_news",
    "ai_news": "ai_news",
    "repo": "repos",
    "paper": "papers",
    "quant": "quant",
}


class Item(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[0-9a-f]{12}$")
    title: str = Field(min_length=1)
    url: str = Field(pattern=r"^https?://")
    source: str
    category: Category
    published_at: datetime
    score: float = Field(ge=0, le=100, default=0)
    metrics: dict[str, float | int] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list, max_length=8)
    summary: str = ""
    why_read: str | None = None
    related_lessons: list[str] = Field(default_factory=list)
    related_terms: list[str] = Field(default_factory=list)
    also_on: list[str] = Field(default_factory=list)
    # Abstract đầy đủ (paper). Không nằm trong file ngày (không serialize); ghi riêng vào abstracts/ (ADR-0010).
    _abstract: str | None = PrivateAttr(default=None)


class SourceStatus(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok", "failed", "skipped"]
    count: int = 0
    error: str | None = None
    fetched_at: datetime | None = None


class AgentInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str
    model: str | None = None
    prompt_version: str | None = None
    calls: int = 0


class RunInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    trigger: Literal["schedule", "manual", "local"]
    duration_s: float = 0
    agent: AgentInfo | None = None


class Sections(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dev_news: list[Item] = Field(default_factory=list)
    ai_news: list[Item] = Field(default_factory=list)
    repos: list[Item] = Field(default_factory=list)
    papers: list[Item] = Field(default_factory=list)
    # Tin Quant (arXiv q-fin, repo, blog); mục tùy chọn, file ngày cũ không có vẫn hợp lệ (ADR-0006).
    quant: list[Item] = Field(default_factory=list)


class DailyData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = SCHEMA_VERSION
    date: Date
    generated_at: datetime
    run: RunInfo
    sources: dict[str, SourceStatus]
    headline: list[str] | None = None
    # Giai đoạn 1 chưa có bài học nên có thể null; Giai đoạn 3 sẽ luôn có giá trị.
    lesson_of_the_day: str | None = None
    sections: Sections
    rising_repos: list[Item] = Field(default_factory=list)


class IndexDay(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: Date
    items: int
    sources_failed: list[str] = Field(default_factory=list)
    lesson: str | None = None


class Index(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = SCHEMA_VERSION
    latest: Date | None = None
    days: list[IndexDay] = Field(default_factory=list)
    archived_months: list[str] = Field(default_factory=list)
