"""Gửi tin Telegram mỗi sáng: link trang, bài học hôm nay và 3 tin nổi bật.

Đã xác minh với tài liệu Bot API (docs/sources.md): `text` bắt buộc, 1-4096 ký tự sau khi phân tích thực thể;
`parse_mode` tùy chọn (dùng HTML); `chat_id` bắt buộc; xem trước link tắt bằng `link_preview_options`.
Token KHÔNG bao giờ được ghi log hay in ra.
"""

from __future__ import annotations

import html
import json
import logging
import os
import sys
import time
from collections.abc import Callable
from pathlib import Path

import httpx
import yaml

from crawler import http
from crawler.lessons import LintError, load_all
from crawler.models import DailyData, Item
from crawler.util import setup_console

log = logging.getLogger("crawler.notify")
API = "https://api.telegram.org/bot{token}/sendMessage"
MAX_TEXT = 4096
TOP_NEWS = 3
ROOT = Path(__file__).resolve().parent.parent.parent


def top_news(day: DailyData, n: int = TOP_NEWS) -> list[Item]:
    pool = [*day.sections.ai_news, *day.sections.dev_news]
    return sorted(pool, key=lambda i: -i.score)[:n]


def _link(url: str, text: str) -> str:
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(text)}</a>'


def build_message(
    day: DailyData,
    site_url: str,
    lesson_title: str | None = None,
    lesson_slug: str | None = None,
    warnings: list[str] | None = None,
) -> str:
    """HTML cho Telegram. Cắt bớt tin cho tới khi vừa 4096 ký tự."""
    base = site_url.rstrip("/")
    head = f"<b>Học mỗi ngày · {day.date.isoformat()}</b>"
    lesson = ""
    if lesson_slug and lesson_title:
        lesson = f"\n\n📚 Bài học hôm nay: {_link(f'{base}/lesson/{lesson_slug}', lesson_title)}"
    alert = ("\n\n⚠️ " + "; ".join(html.escape(w) for w in warnings)) if warnings else ""
    tail = f"{alert}\n\n{_link(base + '/', 'Mở trang Hôm nay')}"
    news = top_news(day)
    while True:
        lines = [
            f"{i}. {_link(item.url, item.title)} ({html.escape(item.source.removeprefix('rss:'))})"
            for i, item in enumerate(news, 1)
        ]
        body = ("\n\n🔥 Tin nổi bật:\n" + "\n".join(lines)) if lines else ""
        text = head + lesson + body + tail
        if len(text) <= MAX_TEXT or not news:
            return text[:MAX_TEXT]
        news = news[:-1]


def send(
    token: str,
    chat_id: str,
    text: str,
    client: httpx.Client,
    *,
    sleep: Callable[[float], None] = time.sleep,
) -> bool:
    """Trả True nếu gửi được. Không ném lỗi; thử lại một lần khi bị 429 theo `retry_after`."""
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }
    for attempt in (1, 2):
        try:
            resp = client.post(API.format(token=token), json=payload)
        except httpx.HTTPError as exc:
            log.warning("Telegram: lỗi mạng (%s)", type(exc).__name__)  # không in URL: có token
            return False
        if resp.status_code == 200 and resp.json().get("ok"):
            return True
        if resp.status_code == 429 and attempt == 1:
            try:
                wait = float(resp.json().get("parameters", {}).get("retry_after", 1))
            except (ValueError, TypeError):
                wait = 1.0
            sleep(min(wait, 30))
            continue
        try:
            desc = resp.json().get("description", "")
        except ValueError:
            desc = ""
        log.warning("Telegram từ chối: HTTP %s %s", resp.status_code, desc[:120])
        return False
    return False


def main() -> int:
    setup_console()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    token, chat_id = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        log.info("Chưa cấu hình TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID: bỏ qua thông báo.")
        return 0
    data_dir = Path(os.environ.get("DATA_DIR", "data"))
    try:
        index = json.loads((data_dir / "index.json").read_text(encoding="utf-8"))
        day = DailyData.model_validate_json(
            (data_dir / f"{index['latest']}.json").read_text(encoding="utf-8")
        )
    except (OSError, ValueError, KeyError) as exc:
        log.warning("Không đọc được dữ liệu mới nhất: %s", exc)
        return 0
    config = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8"))
    site_url = os.environ.get("SITE_URL_FULL") or config.get(
        "site_url", "https://pl1201.github.io/ai-daily"
    )
    title = None
    if day.lesson_of_the_day:
        try:
            lessons, _ = load_all()
            title = next(
                (lsn.meta.title for lsn in lessons if lsn.slug == day.lesson_of_the_day), None
            )
        except LintError:
            pass
    from crawler import health

    text = build_message(day, site_url, title, day.lesson_of_the_day, health.warnings_for(data_dir))
    with http.make_client(config["user_agent"], 20) as client:
        ok = send(token, chat_id, text, client)
    log.info("Gửi Telegram: %s", "thành công" if ok else "thất bại (bỏ qua, không fail workflow)")
    return 0  # thông báo không phải điều kiện để lần chạy thành công


if __name__ == "__main__":
    sys.exit(main())
