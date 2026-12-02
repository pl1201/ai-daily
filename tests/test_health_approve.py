"""Sức khỏe hệ thống và lệnh duyệt nội dung (ADR-0008). Không gọi mạng, không dùng `gh` thật."""

import json
import shutil
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from crawler import approve, health

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = json.loads(
    (ROOT / "tests" / "golden" / "failure_streaks.json").read_text(encoding="utf-8")
)


@pytest.mark.parametrize("case", GOLDEN["cases"], ids=lambda c: c["name"])
def test_ngay_loi_lien_tiep_khop_golden(case):
    assert health.failure_streaks(case["days"]) == case["streaks"]


def write_days(data_dir: Path, days: list[dict[str, str]], start=date(2026, 12, 1)):
    """days[0] là ngày mới nhất."""
    data_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for i, statuses in enumerate(days):
        d = (start - timedelta(days=i)).isoformat()
        payload = {
            "generated_at": f"{d}T00:10:00Z",
            "sources": {k: {"status": v} for k, v in statuses.items()},
        }
        (data_dir / f"{d}.json").write_text(json.dumps(payload), encoding="utf-8")
        entries.append({"date": d})
    (data_dir / "index.json").write_text(
        json.dumps({"latest": entries[0]["date"], "days": entries}), encoding="utf-8"
    )


def test_doc_trang_thai_tu_data_va_canh_bao_tu_3_ngay(tmp_path):
    write_days(tmp_path, [{"hn": "failed", "gh": "ok"}] * 4 + [{"hn": "ok", "gh": "ok"}])
    assert health.load_statuses(tmp_path)[0] == {"hn": "failed", "gh": "ok"}
    assert health.failure_streaks(health.load_statuses(tmp_path)) == {"hn": 4}
    assert health.warnings_for(tmp_path) == ["Nguồn hn lỗi 4 ngày liên tiếp"]
    write_days(tmp_path, [{"hn": "failed"}, {"hn": "failed"}, {"hn": "ok"}])
    assert health.warnings_for(tmp_path) == [], "2 ngày liên tiếp chưa đủ ngưỡng cảnh báo"


def test_thieu_du_lieu_khong_lam_hong(tmp_path):
    assert health.load_statuses(tmp_path) == []
    assert health.warnings_for(tmp_path) == []


def test_tin_telegram_co_canh_bao_nguon_loi_va_van_vua_gioi_han():
    from crawler.models import DailyData, RunInfo, Sections
    from crawler.notify.telegram import MAX_TEXT, build_message

    day = DailyData(
        date=date(2026, 12, 2),
        generated_at=datetime(2026, 12, 2, tzinfo=UTC),
        run=RunInfo(run_id="x", trigger="local"),
        sources={},
        sections=Sections(),
    )
    text = build_message(
        day, "https://example.org/ai-daily", warnings=["Nguồn <hn> lỗi 4 ngày liên tiếp"]
    )
    assert "⚠️ Nguồn &lt;hn&gt; lỗi 4 ngày liên tiếp" in text and len(text) <= MAX_TEXT
    assert "⚠️" not in build_message(day, "https://example.org/ai-daily")


def fake_gh(runs_by_workflow: dict, secrets: list[str] | None):
    def gh(args: list[str]):
        if args[:2] == ["run", "list"]:
            return json.dumps(runs_by_workflow[args[args.index("--workflow") + 1]])
        if args[:2] == ["secret", "list"]:
            return None if secrets is None else json.dumps([{"name": n} for n in secrets])
        return None

    return gh


NOW = datetime(2026, 12, 2, 3, 0, tzinfo=UTC)  # 10:00 giờ VN


def test_bao_cao_cron_chua_chay_theo_lich_va_thieu_secret(tmp_path):
    write_days(tmp_path, [{"a": "ok"}], start=date(2026, 12, 2))
    runs = {
        "daily": [{"createdAt": "x", "event": "workflow_dispatch", "conclusion": "success"}],
        "quant-evening": [],
    }
    lines = health.report(tmp_path, fake_gh(runs, []), NOW)
    text = "\n".join(t for _, t in lines)
    assert "chưa có lần chạy theo lịch" in text and "Cron chưa được kiểm chứng" in text
    assert "thiếu secret TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID" in text


def test_bao_cao_cron_tot_va_secret_day_du(tmp_path):
    write_days(tmp_path, [{"a": "ok"}], start=date(2026, 12, 2))
    sched = [
        {"createdAt": "2026-12-02T00:07:30Z", "event": "schedule", "conclusion": "success"}
    ] * 3
    lines = health.report(
        tmp_path, fake_gh({"daily": sched, "quant-evening": sched}, list(health.SECRETS)), NOW
    )
    levels = {t.split(":")[0]: lv for lv, t in lines}
    assert levels["daily (tin sáng)"] == "ok" and any(
        lv == "ok" and "secret Telegram" in t for lv, t in lines
    )


def test_bao_cao_du_lieu_cu_la_loi(tmp_path):
    write_days(tmp_path, [{"a": "ok"}], start=date(2026, 11, 28))
    lines = health.report(tmp_path, fake_gh({"daily": [], "quant-evening": []}, None), NOW)
    assert lines[0][0] == "bad" and "cách đây" in lines[0][1]
    assert any("Chưa có dữ liệu của hôm nay" in t for _, t in lines)


def test_khong_co_gh_van_bao_cao_phan_cuc_bo(tmp_path):
    write_days(tmp_path, [{"a": "ok"}], start=date(2026, 12, 2))
    lines = health.report(tmp_path, lambda _a: None, NOW)
    assert sum("bỏ qua kiểm tra workflow" in t for _, t in lines) == 2


# ------------------------------------------------------------------ lệnh duyệt


@pytest.fixture
def repo(tmp_path):
    """Bản sao của kho nội dung thật (bài học, thuật ngữ) cộng 1 bài xác suất và 1 alpha."""
    shutil.copytree(ROOT / "lessons", tmp_path / "lessons")
    shutil.copytree(ROOT / "glossary", tmp_path / "glossary")
    (tmp_path / "quant" / "problems").mkdir(parents=True)
    (tmp_path / "quant" / "alphas").mkdir(parents=True)
    for name in ("nam-canh-cua.md", "nam-canh-cua_sim.py"):
        shutil.copy(ROOT / "quant" / "problems" / name, tmp_path / "quant" / "problems")
    for name in ("dao-chieu-5-ngay.md", "operators.yaml"):
        shutil.copy(ROOT / "quant" / "alphas" / name, tmp_path / "quant" / "alphas")
    return tmp_path, "lesson:mlops/ci-cd-for-ml-pipelines"


def test_approve_text_chi_sua_front_matter_va_them_last_verified():
    text = "---\ntitle: x\nstatus: draft\n---\n\nstatus: draft nằm trong thân bài thì giữ nguyên\n"
    out = approve.approve_text(text, date(2026, 12, 2))
    assert "status: reviewed\nlast_verified: 2026-12-02\n---" in out
    assert out.endswith("status: draft nằm trong thân bài thì giữ nguyên\n")
    out2 = approve.approve_text(
        "---\nstatus: draft\nlast_verified: null\n---\nx", date(2026, 12, 2)
    )
    assert out2.count("last_verified") == 1 and "last_verified: 2026-12-02" in out2
    with pytest.raises(approve.ApproveError, match="không phải bản nháp"):
        approve.approve_text(out, date(2026, 12, 3))
    with pytest.raises(approve.ApproveError, match="front-matter"):
        approve.approve_text("không có front-matter", date(2026, 12, 2))


def test_duyet_ba_loai_noi_dung_va_lint_van_xanh(repo):
    root, lesson_ref = repo
    done = approve.approve(
        root, [lesson_ref, "problem:nam-canh-cua", "alpha:dao-chieu-5-ngay"], date(2026, 12, 2)
    )
    assert len(done) == 3
    for rel in (
        f"lessons/{lesson_ref.split(':')[1]}.md",
        "quant/problems/nam-canh-cua.md",
        "quant/alphas/dao-chieu-5-ngay.md",
    ):
        text = (root / rel).read_text(encoding="utf-8")
        assert (
            "status: reviewed" in text
            and "last_verified: 2026-12-02" in text
            and "status: draft" not in text.split("---")[1]
        )


def test_dry_run_khong_ghi_file(repo):
    root, ref = repo
    before = (root / "quant/problems/nam-canh-cua.md").read_text(encoding="utf-8")
    assert approve.approve(
        root, [ref, "problem:nam-canh-cua"], date(2026, 12, 2), dry_run=True
    ) == [ref, "problem:nam-canh-cua"]
    assert (root / "quant/problems/nam-canh-cua.md").read_text(encoding="utf-8") == before


def test_loi_lint_sau_khi_duyet_thi_hoan_tac_tat_ca(repo, monkeypatch):
    root, ref = repo
    before = {p: p.read_text(encoding="utf-8") for p in root.rglob("*.md")}

    def boom(_root):
        raise ValueError("lint giả lập lỗi")

    monkeypatch.setattr(approve, "lint", boom)
    with pytest.raises(approve.ApproveError, match="đã hoàn tác"):
        approve.approve(root, [ref, "alpha:dao-chieu-5-ngay"], date(2026, 12, 2))
    assert {p: p.read_text(encoding="utf-8") for p in root.rglob("*.md")} == before


@pytest.mark.parametrize(
    ("refs", "message"),
    [
        ([], "liệt kê từng mục"),
        (["all"], "dạng đúng"),
        (["problem:khong-co"], "không có file"),
        (["problem:../x"], "dạng đúng"),
        (["alpha:dao-chieu-5-ngay", "alpha:dao-chieu-5-ngay"], "hai lần"),
        (["thing:x"], "dạng đúng"),
    ],
)
def test_tu_choi_dau_vao_sai_va_khong_co_che_do_duyet_tat_ca(repo, refs, message):
    root, _ = repo
    with pytest.raises(approve.ApproveError, match=message):
        approve.approve(root, refs, date(2026, 12, 2))


def test_khong_duyet_lai_bai_da_duyet(repo):
    root, _ = repo
    approve.approve(root, ["alpha:dao-chieu-5-ngay"], date(2026, 12, 2))
    with pytest.raises(approve.ApproveError, match="không phải bản nháp"):
        approve.approve(root, ["alpha:dao-chieu-5-ngay"], date(2026, 12, 3))


def test_kho_that_van_la_ban_nhap_trong_repo():
    """Công cụ có tồn tại nhưng chưa ai chạy: mọi nội dung trong repo vẫn là draft (chỉ chủ dự án duyệt)."""
    for pattern in ("lessons/*/*.md", "quant/problems/[!_]*.md", "quant/alphas/[!_]*.md"):
        for path in ROOT.glob(pattern):
            front = path.read_text(encoding="utf-8").split("---")[1]
            assert "status: draft" in front, f"{path.name} đã bị đổi sang reviewed"
