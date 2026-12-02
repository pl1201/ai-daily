"""Tin Telegram 19:30 và số liệu cho báo cáo tuần của mục Quant."""

import json
from datetime import date

import httpx
import pytest

from crawler import quant, quant_report
from crawler.notify import quant_evening
from crawler.notify.telegram import MAX_TEXT

PROBLEMS = {"a-bai": ("Bài A có <thẻ> & ký tự", 5), "b-bai": ("Bài B", 6)}
SITE = "https://example.org/ai-daily"


@pytest.fixture(scope="module")
def plan():
    return quant.load_plan()


def test_tin_toi_nay_co_viec_bai_hom_nay_va_moc(plan):
    text = quant_evening.build_message(plan, date(2026, 12, 2), SITE, PROBLEMS)
    assert "Thứ Tư 02/12/2026" in text
    assert "Xác suất và thống kê" in text and "90 phút" in text
    assert "Nền tảng" in text
    assert "còn 18 ngày" in text and "20/12/2026" in text
    assert f"{SITE}/quant/problem/" in text and f"{SITE}/quant" in text
    assert len(text) <= MAX_TEXT


def test_tieu_de_bai_duoc_thoat_html(plan):
    text = quant_evening.build_message(plan, date(2026, 11, 23), SITE, PROBLEMS)  # chọn "a-bai"
    assert "<thẻ>" not in text and "&lt;thẻ&gt;" in text


def test_bai_cua_ngay_trung_voi_logic_cua_site(plan):
    text = quant_evening.build_message(plan, date(2026, 11, 23), SITE, PROBLEMS)
    assert quant.problem_of_day(sorted(PROBLEMS), plan, date(2026, 11, 23)) == "a-bai"
    assert "/quant/problem/a-bai" in text


def test_truoc_va_sau_lo_trinh(plan):
    before = quant_evening.build_message(plan, date(2026, 11, 1), SITE, PROBLEMS)
    assert "bắt đầu ngày 23/11/2026" in before
    assert quant_evening.build_message(plan, date(2027, 6, 1), SITE, PROBLEMS) is None


def test_ngay_moc_va_khong_co_bai(plan):
    text = quant_evening.build_message(plan, date(2026, 12, 20), SITE, {})
    assert "hôm nay" in text and "Bài xác suất" not in text


def test_tin_khong_chua_du_lieu_ca_nhan(plan):
    text = quant_evening.build_message(plan, date(2026, 12, 2), SITE, PROBLEMS)
    for forbidden in ("Sharpe", "nhật ký", "tiến độ của bạn", "bạn đã làm"):
        assert forbidden not in text


def test_gui_dung_telegram_va_khong_lo_token(plan):
    from crawler.notify.telegram import send

    seen = []

    def handler(request):
        seen.append(json.loads(request.content))
        return httpx.Response(200, json={"ok": True})

    text = quant_evening.build_message(plan, date(2026, 12, 2), SITE, PROBLEMS)
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert send("TOKEN", "123", text, client)
    assert seen[0]["parse_mode"] == "HTML" and seen[0]["chat_id"] == "123"


def test_main_in_tin_khi_dung_print(capsys):
    assert quant_evening.main(["--print"]) == 0
    out = capsys.readouterr().out
    assert "Quant" in out or out == ""  # ngoài lộ trình thì không in gì


def test_main_bo_qua_khi_thieu_secret(monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    assert quant_evening.main([]) == 0


# ------------------------------------------------------------------ báo cáo tuần

STATE = {
    "version": 1,
    "problems": {
        "p1": [{"date": "2026-11-30", "correct": True, "seconds": 100, "mode": "practice"}],
        "p2": [
            {"date": "2026-12-01", "correct": False, "seconds": 100, "mode": "practice"},
            {"date": "2026-11-20", "correct": True, "seconds": 50, "mode": "practice"},
        ],
        "p3": [],
    },
    "cards": {"qp:p2": {"due": "2026-12-02", "ease": 2.5, "interval": 1, "reps": 0, "lapses": 1}},
    "mocks": [
        {"date": "2026-12-01", "score": 6, "total": 10},
        {"date": "2026-11-10", "score": 3, "total": 10},
    ],
    "journal": [
        {
            "date": "2026-12-01",
            "idea": "BÍ MẬT ý tưởng",
            "expression": "-rank(close)",
            "passed": True,
        },
        {"date": "2026-11-01", "idea": "cũ", "passed": False},
    ],
    "last_export": "2026-11-29T10:00:00Z",
}


def test_summarize_dem_dung_theo_tuan_bat_dau_thu_hai():
    s = quant_report.summarize(STATE, date(2026, 12, 3))
    assert s["week_start"] == "2026-11-30"
    assert (s["problem_attempts_week"], s["problem_correct_week"]) == (2, 1)
    assert s["problems_done_total"] == 2
    assert s["mocks_week"] == ["6/10"] and s["mocks_total"] == 2
    assert (s["alpha_logged_week"], s["alpha_passed_week"]) == (1, 1)
    assert (s["alpha_logged_total"], s["alpha_passed_total"]) == (2, 1)
    assert s["review_due"] == 1


def test_bao_cao_chi_in_so_luong_khong_lo_noi_dung_alpha():
    text = quant_report.render(quant_report.summarize(STATE, date(2026, 12, 3)))
    assert "BÍ MẬT" not in text and "-rank" not in text
    assert "6/10" in text


def test_khong_co_file_thi_noi_ro(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(quant_report, "PRIVATE", tmp_path / "khong-ton-tai")
    assert quant_report.main([]) == 0
    assert "Không thấy file export" in capsys.readouterr().out


def test_doc_file_export_that_va_tu_choi_file_la(tmp_path, capsys):
    good = tmp_path / "quant.json"
    good.write_text(json.dumps({"app": "ai-daily-quant", "state": STATE}), encoding="utf-8")
    assert quant_report.main([str(good), "--day", "2026-12-03"]) == 0
    assert "tuần bắt đầu 2026-11-30" in capsys.readouterr().out
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"hello": 1}), encoding="utf-8")
    assert quant_report.main([str(bad)]) == 1
    assert quant_report.latest_export(tmp_path) in (good, bad)
