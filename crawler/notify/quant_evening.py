"""Tin Telegram 19:30 mỗi tối: việc WorldQuant tối nay (từ quant/plan.yaml) và bài xác suất của ngày.

Chỉ dùng dữ liệu công khai trong repo. KHÔNG có tiến độ cá nhân: Actions không thấy localStorage (ADR-0006).
`python -m crawler.notify.quant_evening --print` in tin ra màn hình thay vì gửi (kiểm tra cục bộ, không cần token).
Token KHÔNG bao giờ được ghi log hay in ra.
"""

from __future__ import annotations

import html
import logging
import os
import sys
from datetime import date
from pathlib import Path

import yaml

from crawler import http, quant
from crawler.lessons import LintError
from crawler.notify.telegram import MAX_TEXT, send
from crawler.quant_problems import load_all
from crawler.util import setup_console, utc_now, vn_date

log = logging.getLogger("crawler.notify.quant")
ROOT = Path(__file__).resolve().parent.parent.parent
WEEKDAY_VN = {
    "mon": "Thứ Hai",
    "tue": "Thứ Ba",
    "wed": "Thứ Tư",
    "thu": "Thứ Năm",
    "fri": "Thứ Sáu",
    "sat": "Thứ Bảy",
    "sun": "Chủ nhật",
}


def _link(url: str, text: str) -> str:
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(text)}</a>'


def _fmt(d: date) -> str:
    return d.strftime("%d/%m/%Y")


def build_message(
    plan: quant.Plan, day: date, site_url: str, problems: dict[str, tuple[str, int]]
) -> str | None:
    """HTML cho Telegram. `problems`: {slug: (tiêu đề, phút mục tiêu)}. Trả None nếu lộ trình đã kết thúc."""
    base = site_url.rstrip("/")
    state = quant.state(plan, day)
    if state == "after":
        return None
    head = f"<b>Quant tối nay · {WEEKDAY_VN[quant.weekday_key(day)]} {_fmt(day)}</b>"
    if state == "before":
        parts = [head, f"Lộ trình bắt đầu ngày {_fmt(plan.start)}."]
    else:
        tasks = quant.today_tasks(plan, day)
        assert tasks is not None
        items = "\n".join(f"• {html.escape(i)}" for i in tasks.items)
        phase = quant.current_phase(plan, day)
        parts = [
            head,
            f"🎯 <b>{html.escape(tasks.focus)}</b> (khoảng {tasks.minutes} phút)\n{items}",
        ]
        if phase:
            parts.append(f"Giai đoạn: {html.escape(phase.name)}")
    pod = quant.problem_of_day(sorted(problems), plan, day)
    if pod:
        title, minutes = problems[pod]
        parts.append(
            f"🧮 Bài xác suất hôm nay: {_link(f'{base}/quant/problem/{pod}', title)} (mục tiêu {minutes} phút)"
        )
    nxt = quant.next_milestone(plan, day)
    if nxt and nxt.date:
        left = quant.days_until(nxt.date, day)
        when = "hôm nay" if left == 0 else f"còn {left} ngày"
        parts.append(f"⏳ Mốc gần nhất ({when}): {html.escape(nxt.title)} ({_fmt(nxt.date)})")
    parts.append(_link(f"{base}/quant", "Mở mục Quant"))
    return "\n\n".join(parts)[:MAX_TEXT]


def main(argv: list[str] | None = None) -> int:
    setup_console()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = sys.argv[1:] if argv is None else argv
    dry = "--print" in args
    token, chat_id = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not dry and (not token or not chat_id):
        log.info("Chưa cấu hình TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID: bỏ qua thông báo.")
        return 0
    try:
        plan = quant.load_plan()
        problems = {p.slug: (p.meta.title, p.meta.target_minutes) for p in load_all()}
    except (ValueError, LintError, OSError) as exc:
        log.warning("Không đọc được lộ trình hoặc bài xác suất: %s", exc)
        return 0
    config = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))
    site_url = os.environ.get("SITE_URL_FULL") or config.get(
        "site_url", "https://pl1201.github.io/ai-daily"
    )
    text = build_message(plan, vn_date(utc_now()), site_url, problems)
    if text is None:
        log.info("Lộ trình Quant đã kết thúc: không gửi.")
        return 0
    if dry:
        print(text)
        return 0
    with http.make_client(config["user_agent"], 20) as client:
        ok = send(token or "", chat_id or "", text, client)
    log.info("Gửi Telegram (Quant): %s", "thành công" if ok else "thất bại (bỏ qua)")
    return 0  # thông báo không phải điều kiện để workflow thành công


if __name__ == "__main__":
    sys.exit(main())
