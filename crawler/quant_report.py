"""Số liệu Quant cho báo cáo tuần, đọc từ file export JSON của bạn (đặt trong private/, đã gitignore).

`python -m crawler.quant_report [file.json] [--day YYYY-MM-DD]`

- Chỉ in SỐ LƯỢNG (bài đã làm, điểm thi thử, số alpha đã ghi); KHÔNG in biểu thức, ý tưởng hay ghi chú alpha.
- Không có file thì nói rõ là không thấy số liệu cá nhân (tiến độ nằm trong trình duyệt, Actions không thấy).
- Cùng cách tính tuần (bắt đầu thứ Hai) như site/src/lib/quant-state.ts.
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

from crawler.util import setup_console, utc_now, vn_date

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = ROOT / "private"


def week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


def latest_export(directory: Path = PRIVATE) -> Path | None:
    files = (
        sorted(directory.glob("*.json"), key=lambda p: p.stat().st_mtime)
        if directory.exists()
        else []
    )
    return files[-1] if files else None


def load_state(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    state = data["state"] if data.get("app") == "ai-daily-quant" else data
    if not isinstance(state, dict) or not isinstance(state.get("version"), int):
        raise ValueError("không phải file export Quant của ứng dụng này")
    return state


def _in_week(day: str, start: date) -> bool:
    try:
        return start <= date.fromisoformat(day) < start + timedelta(days=7)
    except ValueError:
        return False


def summarize(state: dict, today: date) -> dict:
    start = week_start(today)
    problems = state.get("problems") or {}
    attempts = [(slug, a) for slug, lst in problems.items() for a in lst if isinstance(a, dict)]
    week_attempts = [(s, a) for s, a in attempts if _in_week(str(a.get("date", "")), start)]
    mocks = [m for m in state.get("mocks") or [] if isinstance(m, dict)]
    week_mocks = [m for m in mocks if _in_week(str(m.get("date", "")), start)]
    journal = [e for e in state.get("journal") or [] if isinstance(e, dict)]
    week_journal = [e for e in journal if _in_week(str(e.get("date", "")), start)]
    cards = state.get("cards") or {}
    due = [
        c
        for k, c in cards.items()
        if k.startswith("qp:") and str(c.get("due", "9")) <= today.isoformat()
    ]
    return {
        "week_start": start.isoformat(),
        "problems_done_total": sum(1 for lst in problems.values() if lst),
        "problem_attempts_week": len(week_attempts),
        "problem_correct_week": sum(1 for _, a in week_attempts if a.get("correct")),
        "mocks_week": [f"{m.get('score')}/{m.get('total')}" for m in week_mocks],
        "mocks_total": len(mocks),
        "alpha_logged_week": len(week_journal),
        "alpha_passed_week": sum(1 for e in week_journal if e.get("passed")),
        "alpha_logged_total": len(journal),
        "alpha_passed_total": sum(1 for e in journal if e.get("passed")),
        "review_due": len(due),
        "last_export": state.get("last_export"),
    }


def render(s: dict) -> str:
    mocks = ", ".join(s["mocks_week"]) if s["mocks_week"] else "chưa thi"
    return "\n".join(
        [
            f"Quant, tuần bắt đầu {s['week_start']} (số liệu từ file export của bạn):",
            f"- Bài xác suất: {s['problem_attempts_week']} lượt làm trong tuần "
            f"({s['problem_correct_week']} đúng); tổng {s['problems_done_total']} bài đã làm; {s['review_due']} bài đến hạn ôn.",
            f"- Thi thử trong tuần: {mocks} (tổng {s['mocks_total']} lần).",
            f"- Nhật ký alpha: {s['alpha_logged_week']} mục trong tuần ({s['alpha_passed_week']} qua); "
            f"tổng {s['alpha_logged_total']} mục ({s['alpha_passed_total']} qua).",
            f"- Lần xuất sao lưu gần nhất: {s['last_export'] or 'chưa từng'}.",
        ]
    )


def main(argv: list[str] | None = None) -> int:
    setup_console()
    args = list(sys.argv[1:] if argv is None else argv)
    today = vn_date(utc_now())
    if "--day" in args:
        i = args.index("--day")
        today = date.fromisoformat(args[i + 1])
        del args[i : i + 2]
    path = Path(args[0]) if args else latest_export()
    if path is None or not path.exists():
        print(
            "Không thấy file export trong private/. Số liệu Quant cá nhân nằm trong trình duyệt của bạn: "
            "vào /quant, bấm 'Xuất JSON' rồi đặt file vào thư mục private/ (đã gitignore)."
        )
        return 0
    try:
        state = load_state(path)
    except (OSError, ValueError, KeyError) as exc:
        print(f"Không đọc được {path.name}: {exc}", file=sys.stderr)
        return 1
    print(render(summarize(state, today)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
