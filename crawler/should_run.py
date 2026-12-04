"""Cổng của workflow `daily`: lượt theo lịch có cần chạy không? (runbook mục 4b)

Lịch GitHub có thể trễ hoặc bị bỏ, nên `daily` có nhiều lượt mỗi sáng. Lượt theo lịch chỉ chạy khi CHƯA có
`data/<hôm nay giờ VN>.json`; chạy tay luôn chạy. Chỉ dùng thư viện chuẩn để job cổng không cần cài gì.
Ghi `run=true|false` vào $GITHUB_OUTPUT nếu có.
"""

from __future__ import annotations

import os
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def vn_today(now: datetime) -> date:
    return (now.astimezone(UTC) + timedelta(hours=7)).date()


def decide(event: str, data_dir: Path, now: datetime) -> tuple[bool, str]:
    if event != "schedule":
        return True, f"sự kiện '{event}': luôn chạy"
    today = vn_today(now).isoformat()
    if (data_dir / f"{today}.json").exists():
        return False, f"đã có dữ liệu {today}: bỏ qua lượt theo lịch này"
    return True, f"chưa có dữ liệu {today}: chạy"


def main() -> int:
    event = os.environ.get("EVENT_NAME", "workflow_dispatch")
    run, reason = decide(event, ROOT / "data", datetime.now(UTC))
    print(reason)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"run={'true' if run else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
