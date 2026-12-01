"""Đọc/ghi data/YYYY-MM-DD.json và data/index.json, kiểm tra JSON Schema trước khi ghi."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import jsonschema

from crawler.models import DailyData, Index, IndexDay, Item

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schema"


class SchemaError(Exception):
    pass


def _validate(payload: dict, schema_file: str) -> None:
    schema = json.loads((SCHEMA_DIR / schema_file).read_text(encoding="utf-8"))
    try:
        jsonschema.validate(payload, schema, format_checker=jsonschema.FormatChecker())
    except jsonschema.ValidationError as exc:
        where = "/".join(str(p) for p in exc.absolute_path) or "(gốc)"
        raise SchemaError(f"{schema_file}: {exc.message} tại {where}") from exc


def _dump(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)  # ghi nguyên tử: không bao giờ để lại file hỏng nửa chừng


def write_day(data_dir: Path, day: DailyData) -> Path:
    payload = json.loads(day.model_dump_json())
    _validate(payload, "daily.schema.json")  # sai schema thì không ghi gì cả
    path = data_dir / f"{day.date.isoformat()}.json"
    _dump(path, payload)
    write_index(data_dir, day)
    return path


def read_index(data_dir: Path) -> Index:
    path = data_dir / "index.json"
    if not path.exists():
        return Index()
    return Index.model_validate_json(path.read_text(encoding="utf-8"))


def write_index(data_dir: Path, day: DailyData) -> None:
    index = read_index(data_dir)
    entry = IndexDay(
        date=day.date,
        items=sum(len(getattr(day.sections, f)) for f in type(day.sections).model_fields),
        sources_failed=sorted(n for n, s in day.sources.items() if s.status == "failed"),
        lesson=day.lesson_of_the_day,
    )
    days = {d.date: d for d in index.days}
    days[day.date] = entry
    index.days = sorted(days.values(), key=lambda d: d.date, reverse=True)
    index.latest = index.days[0].date
    payload = json.loads(index.model_dump_json())
    _validate(payload, "index.schema.json")
    _dump(data_dir / "index.json", payload)


def previous_stars(data_dir: Path, before: date) -> dict[str, int]:
    """Số sao của các repo trong file ngày gần nhất trước `before` (để tính tăng nhanh)."""
    days = sorted(
        (p for p in data_dir.glob("????-??-??.json") if p.stem < before.isoformat()),
        reverse=True,
    )
    if not days:
        return {}
    prev = DailyData.model_validate_json(days[0].read_text(encoding="utf-8"))
    pool: list[Item] = [*prev.sections.repos, *prev.rising_repos]
    return {i.id: int(i.metrics["stars"]) for i in pool if "stars" in i.metrics}
