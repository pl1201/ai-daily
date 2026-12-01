import json

import httpx

from crawler.notify.telegram import MAX_TEXT, build_message, send, top_news
from crawler.runner import build_adapters, run
from tests.conftest import NOW, make_mock_client
from tests.routing import make_handler


def make_day(config, interests, tmp_path, no_sleep):
    adapters = build_adapters(config, sleep=no_sleep)
    return run(
        config, make_mock_client(make_handler()), tmp_path, interests, adapters=adapters, now=NOW
    )


def test_message_has_lesson_news_and_site_link(config, interests, tmp_path, no_sleep):
    day = make_day(config, interests, tmp_path, no_sleep)
    text = build_message(day, "https://x.test/app/", "Bài học thử", "mlops/bai-thu")
    assert "Học mỗi ngày · 2026-12-02" in text
    assert 'href="https://x.test/app/lesson/mlops/bai-thu"' in text
    assert "Bài học thử" in text
    assert text.count("<a href=") >= 3 and len(top_news(day)) == 3
    assert text.rstrip().endswith("Mở trang Hôm nay</a>")


def test_message_escapes_html_in_titles(config, interests, tmp_path, no_sleep):
    day = make_day(config, interests, tmp_path, no_sleep)
    item = day.sections.dev_news[0]
    item.title = "Why <script>alert(1)</script> & friends"
    item.score = 100
    text = build_message(day, "https://x.test", None, None)
    assert "<script>" not in text
    assert "&lt;script&gt;" in text and "&amp; friends" in text


def test_message_never_exceeds_telegram_limit(config, interests, tmp_path, no_sleep):
    day = make_day(config, interests, tmp_path, no_sleep)
    for item in top_news(day):
        item.title = "x" * 2500
    text = build_message(day, "https://x.test", "L" * 100, "a/b")
    assert len(text) <= MAX_TEXT


def test_send_success_and_payload(config):
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"ok": True})

    assert send("TOKEN123", "42", "xin chào", make_mock_client(handler)) is True
    assert seen["body"] == {
        "chat_id": "42",
        "text": "xin chào",
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }
    assert seen["url"] == "https://api.telegram.org/botTOKEN123/sendMessage"


def test_send_failure_is_swallowed_and_token_not_logged(caplog):
    client = make_mock_client(
        lambda r: httpx.Response(400, json={"ok": False, "description": "chat not found"})
    )
    with caplog.at_level("WARNING"):
        assert send("SECRET-TOKEN", "1", "x", client) is False
    assert "SECRET-TOKEN" not in caplog.text
    assert "chat not found" in caplog.text


def test_send_network_error_does_not_leak_token_or_raise(caplog):
    def handler(request):
        raise httpx.ConnectError("boom", request=request)

    with caplog.at_level("WARNING"):
        assert send("SECRET-TOKEN", "1", "x", make_mock_client(handler)) is False
    assert "SECRET-TOKEN" not in caplog.text


def test_send_retries_once_on_429_with_retry_after(no_sleep):
    seq = iter(
        [
            httpx.Response(429, json={"ok": False, "parameters": {"retry_after": 3}}),
            httpx.Response(200, json={"ok": True}),
        ]
    )
    assert send("T", "1", "x", make_mock_client(lambda r: next(seq)), sleep=no_sleep) is True
    assert no_sleep == [3.0]


def test_send_gives_up_after_second_429(no_sleep):
    client = make_mock_client(
        lambda r: httpx.Response(429, json={"parameters": {"retry_after": 1}})
    )
    assert send("T", "1", "x", client, sleep=no_sleep) is False


def test_main_without_token_is_a_noop(monkeypatch):
    from crawler.notify.telegram import main

    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    assert main() == 0
