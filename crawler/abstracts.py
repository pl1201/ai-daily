"""Lưu abstract đầy đủ của paper đã vào bản tin: `abstracts/YYYY-MM.jsonl` (ADR-0010).

Điều khoản arXiv cho phép lưu và dùng metadata (docs/sources.md). Chỉ lưu paper đã được chọn vào bản tin (mục paper
và arXiv q-fin), để repo không phình. Mỗi `id` chỉ một dòng mỗi tháng. Dùng cho trích xuất tri thức chạy theo lô.
"""

from __future__ import annotations

import json
from pathlib import Path

from crawler.models import DailyData, Item

MIN_CHARS = 80  # ngắn hơn thế thì không phải abstract (ví dụ chỉ có tiêu đề)


def candidates(day: DailyData) -> list[Item]:
    """Paper AI và paper arXiv q-fin trong bản tin, có abstract đủ dài."""
    pool = [*day.sections.papers, *[i for i in day.sections.quant if i.source == "arxiv_quant"]]
    return [i for i in pool if (i._abstract or "") and len(i._abstract or "") >= MIN_CHARS]


def append(root: Path, day: DailyData) -> tuple[Path, int]:
    """Ghi thêm các abstract mới của `day`; trả (file, số dòng mới). Không ghi lại id đã có trong tháng."""
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{day.date.isoformat()[:7]}.jsonl"
    seen: set[str] = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                seen.add(json.loads(line)["id"])
            except (ValueError, KeyError):
                continue
    new = [i for i in candidates(day) if i.id not in seen]
    if new:
        with path.open("a", encoding="utf-8", newline="\n") as f:
            for i in new:
                row = {
                    "id": i.id,
                    "url": i.url,
                    "title": i.title,
                    "source": i.source,
                    "date": day.date.isoformat(),
                    "abstract": i._abstract,
                }
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path, len(new)
