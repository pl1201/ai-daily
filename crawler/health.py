"""Theo dõi sức khỏe hệ thống (ADR-0008): ngày lỗi liên tiếp của từng nguồn và `make health`.

- `failure_streaks`: số ngày liên tiếp (tính từ ngày mới nhất lùi về trước) mà một nguồn ở trạng thái `failed`.
  PHẢI giống site/src/lib/health.ts; đối chiếu bằng tests/golden/failure_streaks.json.
- `python -m crawler.health`: báo cáo kiểm tra chủ động (dữ liệu, lần chạy theo lịch, secret). Chỉ thông tin;
  `--strict` thoát mã 1 nếu có mục ✗.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import yaml

from crawler.util import setup_console, utc_now, vn_date

ROOT = Path(__file__).resolve().parent.parent
STREAK_WARN = 3  # từ ngày lỗi liên tiếp này trở đi thì cảnh báo
STALE_HOURS = 30  # cron 07:07 mỗi ngày: quá 30 giờ nghĩa là đã lỡ ít nhất một lần
SECRETS = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")


def failure_streaks(days: list[dict[str, str]]) -> dict[str, int]:
    """`days`: mỗi phần tử là {tên nguồn: trạng thái}, mới nhất đứng đầu. Chỉ trả nguồn có chuỗi > 0."""
    out: dict[str, int] = {}
    if not days:
        return out
    for source in days[0]:
        n = 0
        for day in days:
            if day.get(source) == "failed":
                n += 1
            else:
                break
        if n:
            out[source] = n
    return out


def load_statuses(data_dir: Path, limit: int = 14) -> list[dict[str, str]]:
    """Trạng thái nguồn của `limit` ngày gần nhất trong data/index.json, mới nhất trước."""
    try:
        index = json.loads((data_dir / "index.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out: list[dict[str, str]] = []
    for entry in index.get("days", [])[:limit]:
        try:
            day = json.loads((data_dir / f"{entry['date']}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError, KeyError):
            continue
        out.append({name: s["status"] for name, s in day.get("sources", {}).items()})
    return out


def warnings_for(data_dir: Path) -> list[str]:
    streaks = failure_streaks(load_statuses(data_dir))
    return [
        f"Nguồn {name} lỗi {n} ngày liên tiếp"
        for name, n in sorted(streaks.items(), key=lambda kv: -kv[1])
        if n >= STREAK_WARN
    ]


# --------------------------------------------------------------------------- make health

GhRunner = Callable[[list[str]], str | None]


def run_gh(args: list[str]) -> str | None:
    try:
        done = subprocess.run(
            ["gh", *args], capture_output=True, text=True, encoding="utf-8", timeout=60, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def _line(level: str, text: str) -> str:
    return f"{ {'ok': '✓', 'warn': '⚠', 'bad': '✗', 'info': '·'}[level] } {text}"


def report(
    data_dir: Path, gh: GhRunner = run_gh, now: datetime | None = None
) -> list[tuple[str, str]]:
    """Danh sách (mức, nội dung); mức: ok, warn, bad, info."""
    now = now or utc_now()
    out: list[tuple[str, str]] = []
    try:
        index = json.loads((data_dir / "index.json").read_text(encoding="utf-8"))
        latest = index["latest"]
        day = json.loads((data_dir / f"{latest}.json").read_text(encoding="utf-8"))
        age_h = (
            now - datetime.fromisoformat(day["generated_at"].replace("Z", "+00:00"))
        ).total_seconds() / 3600
        level = "ok" if age_h <= STALE_HOURS else "bad"
        out.append(
            (
                level,
                f"Dữ liệu mới nhất: {latest}, tạo cách đây {age_h:.0f} giờ (ngưỡng {STALE_HOURS} giờ)",
            )
        )
        today = vn_date(now).isoformat()
        if latest != today:
            out.append(
                (
                    "warn",
                    f"Chưa có dữ liệu của hôm nay ({today}); cron 07:07 giờ VN có thể chưa chạy",
                )
            )
    except (OSError, ValueError, KeyError):
        out.append(("bad", f"Không đọc được {data_dir / 'index.json'}"))
    for name, n in sorted(failure_streaks(load_statuses(data_dir)).items(), key=lambda kv: -kv[1]):
        out.append(("bad" if n >= STREAK_WARN else "warn", f"Nguồn {name} lỗi {n} ngày liên tiếp"))

    for workflow, label in (
        ("daily", "daily (tin sáng)"),
        ("quant-evening", "quant-evening (tin tối)"),
    ):
        raw = gh(
            [
                "run",
                "list",
                "--workflow",
                workflow,
                "--limit",
                "30",
                "--json",
                "createdAt,event,conclusion",
            ]
        )
        if raw is None:
            out.append(
                ("info", f"Không có `gh` hoặc chưa đăng nhập: bỏ qua kiểm tra workflow {label}")
            )
            continue
        runs = json.loads(raw or "[]")
        scheduled = [r for r in runs if r["event"] == "schedule"]
        ok = [r for r in scheduled if r["conclusion"] == "success"]
        if not scheduled:
            out.append(
                (
                    "warn",
                    f"{label}: chưa có lần chạy theo lịch nào (chỉ có {len(runs)} lần chạy tay hoặc khác). Cron chưa được kiểm chứng",
                )
            )
        else:
            last = scheduled[0]
            level = "ok" if last["conclusion"] == "success" else "bad"
            out.append(
                (
                    level,
                    f"{label}: {len(ok)}/{len(scheduled)} lần theo lịch thành công; gần nhất {last['createdAt']} ({last['conclusion']})",
                )
            )

    raw = gh(["secret", "list", "--json", "name"])
    if raw is not None:
        names = {s["name"] for s in json.loads(raw or "[]")}
        missing = [s for s in SECRETS if s not in names]
        if missing:
            out.append(
                (
                    "info",
                    f"Telegram chưa bật (thiếu secret {', '.join(missing)}); tin sáng và tối sẽ không gửi. Xem runbook mục 6",
                )
            )
        else:
            out.append(
                ("ok", "Đã cấu hình secret Telegram (việc gửi thật vẫn cần bạn xác nhận bằng mắt)")
            )
    return out


def main(argv: list[str] | None = None) -> int:
    setup_console()
    args = sys.argv[1:] if argv is None else argv
    data_dir = Path(ROOT / "data")
    lines = report(data_dir)
    print("Kiểm tra sức khỏe hệ thống\n")
    for level, text in lines:
        print(_line(level, text))
    config = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))
    print(f"\nSite: {config.get('site_url')}")
    bad = [t for lv, t in lines if lv == "bad"]
    return 1 if ("--strict" in args and bad) else 0


if __name__ == "__main__":
    sys.exit(main())
