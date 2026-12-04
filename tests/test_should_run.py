"""Cổng của workflow daily: lượt theo lịch bỏ qua khi đã có dữ liệu hôm nay (runbook mục 4b)."""

import os
import re
from datetime import UTC, datetime
from pathlib import Path

import pytest

from crawler import should_run

ROOT = Path(__file__).resolve().parent.parent


def test_ngay_viet_nam_doi_luc_17h_utc():
    assert (
        should_run.vn_today(datetime(2026, 12, 2, 16, 59, tzinfo=UTC)).isoformat() == "2026-12-02"
    )
    assert should_run.vn_today(datetime(2026, 12, 2, 17, 0, tzinfo=UTC)).isoformat() == "2026-12-03"


@pytest.mark.parametrize(
    ("event", "has_today", "expected"),
    [
        ("schedule", False, True),
        ("schedule", True, False),
        ("workflow_dispatch", True, True),
        ("workflow_dispatch", False, True),
    ],
)
def test_quyet_dinh(tmp_path, event, has_today, expected):
    now = datetime(2026, 12, 3, 0, 37, tzinfo=UTC)  # 07:37 giờ VN, lượt thứ hai
    if has_today:
        (tmp_path / "2026-12-03.json").write_text("{}", encoding="utf-8")
    (tmp_path / "2026-12-02.json").write_text("{}", encoding="utf-8")  # dữ liệu hôm qua không tính
    run, reason = should_run.decide(event, tmp_path, now)
    assert run is expected and reason


def test_ghi_ra_github_output(tmp_path, monkeypatch, capsys):
    out = tmp_path / "out.txt"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setenv("EVENT_NAME", "workflow_dispatch")
    assert should_run.main() == 0
    assert out.read_text(encoding="utf-8") == "run=true\n"
    assert "luôn chạy" in capsys.readouterr().out


def test_workflow_co_cong_va_ba_luot_lich():
    yml = (ROOT / ".github" / "workflows" / "daily.yml").read_text(encoding="utf-8")
    assert re.findall(r'cron: "([^"]+)"', yml) == ["7 0 * * *", "37 0 * * *", "17 2 * * *"]
    assert "python3 -m crawler.should_run" in yml
    assert "needs: gate" in yml and "if: needs.gate.outputs.run == 'true'" in yml
    assert os.path.getsize(ROOT / "crawler" / "should_run.py") > 0
