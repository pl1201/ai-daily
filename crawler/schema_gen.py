"""Sinh schema/*.json từ model pydantic (`make schema`); test kiểm tra file khớp model."""

from __future__ import annotations

import json
from pathlib import Path

from crawler.models import DailyData, Index

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schema"


def render() -> dict[str, str]:
    out = {}
    for filename, model in (("daily.schema.json", DailyData), ("index.schema.json", Index)):
        schema = model.model_json_schema()
        out[filename] = json.dumps(schema, ensure_ascii=False, indent=2) + "\n"
    return out


def main() -> None:
    SCHEMA_DIR.mkdir(exist_ok=True)
    for filename, text in render().items():
        (SCHEMA_DIR / filename).write_text(text, encoding="utf-8")
        print("wrote", SCHEMA_DIR / filename)


if __name__ == "__main__":
    main()
