"""Gộp dữ liệu ngày cũ hơn 90 ngày vào archive/YYYY-MM.json (SPEC mục 12): `python -m crawler.archive`.

- data/YYYY-MM-DD.json cũ hơn `keep_days` được chuyển vào archive/YYYY-MM.json (khóa theo ngày).
- data/index.json bỏ các ngày đã chuyển và ghi tháng vào `archived_months`.
- Idempotent: chạy lại không đổi gì; không bao giờ xóa file ngày trước khi archive đã được ghi xong.
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

from crawler import storage
from crawler.models import Index
from crawler.util import setup_console, utc_now, vn_date

KEEP_DAYS = 90


def archive_old(
    data_dir: Path, archive_dir: Path, today: date, keep_days: int = KEEP_DAYS
) -> list[Path]:
    """Trả danh sách file ngày đã chuyển vào archive."""
    cutoff = today - timedelta(days=keep_days)
    old = sorted(p for p in data_dir.glob("????-??-??.json") if date.fromisoformat(p.stem) < cutoff)
    if not old:
        return []

    by_month: dict[str, list[Path]] = {}
    for path in old:
        by_month.setdefault(path.stem[:7], []).append(path)

    archive_dir.mkdir(parents=True, exist_ok=True)
    for month, paths in by_month.items():
        target = archive_dir / f"{month}.json"
        bundle = (
            json.loads(target.read_text(encoding="utf-8"))
            if target.exists()
            else {"schema_version": 1, "month": month, "days": {}}
        )
        for path in paths:
            bundle["days"][path.stem] = json.loads(path.read_text(encoding="utf-8"))
        bundle["days"] = dict(sorted(bundle["days"].items()))
        tmp = target.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(bundle, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        tmp.replace(target)  # archive ghi xong rồi mới xóa file gốc

    index = storage.read_index(data_dir)
    moved = {p.stem for p in old}
    index.days = [d for d in index.days if d.date.isoformat() not in moved]
    index.archived_months = sorted(set(index.archived_months) | set(by_month))
    index.latest = index.days[0].date if index.days else index.latest
    payload = json.loads(Index.model_validate(index.model_dump()).model_dump_json())
    storage._validate(payload, "index.schema.json")
    storage._dump(data_dir / "index.json", payload)

    for path in old:
        path.unlink()
    return old


def main() -> int:
    setup_console()
    moved = archive_old(Path("data"), Path("archive"), vn_date(utc_now()))
    print(f"Đã chuyển {len(moved)} file ngày vào archive/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
