import json
from datetime import date, timedelta

from crawler import archive, storage
from crawler.models import DailyData
from crawler.runner import build_adapters, run
from tests.conftest import NOW, make_mock_client
from tests.routing import make_handler


def populate(config, interests, data_dir, days_ago, no_sleep):
    """Ghi file ngày thật (qua pipeline) cho các ngày cách đây `days_ago` ngày so với 2026-12-02."""
    for n in days_ago:
        day = run(
            config,
            make_mock_client(make_handler()),
            data_dir,
            interests,
            adapters=build_adapters(config, sleep=no_sleep),
            now=NOW - timedelta(days=n),
        )
        storage.write_day(data_dir, day)


def test_old_days_move_to_monthly_archive(config, interests, tmp_path, no_sleep):
    data, arch = tmp_path / "data", tmp_path / "archive"
    populate(config, interests, data, [0, 1, 95, 100, 130], no_sleep)
    today = date(2026, 12, 2)
    moved = archive.archive_old(data, arch, today)

    assert {p.stem for p in moved} == {
        "2026-08-24",
        "2026-08-29",
        "2026-07-25",
    }  # 130, 95, 100 ngày trước
    remaining = sorted(p.stem for p in data.glob("????-??-??.json"))
    assert remaining == ["2026-12-01", "2026-12-02"]
    months = {p.stem for p in arch.glob("*.json")}
    assert months == {"2026-07", "2026-08"}
    august = json.loads((arch / "2026-08.json").read_text(encoding="utf-8"))
    assert list(august["days"]) == ["2026-08-24", "2026-08-29"]
    # nội dung ngày trong archive vẫn là dữ liệu hợp lệ
    DailyData.model_validate(august["days"]["2026-08-29"])

    index = storage.read_index(data)
    assert [d.date.isoformat() for d in index.days] == ["2026-12-02", "2026-12-01"]
    assert index.archived_months == ["2026-07", "2026-08"]
    assert index.latest.isoformat() == "2026-12-02"


def test_archive_is_idempotent_and_merges_into_existing_month(
    config, interests, tmp_path, no_sleep
):
    data, arch = tmp_path / "data", tmp_path / "archive"
    populate(config, interests, data, [0, 100], no_sleep)
    today = date(2026, 12, 2)
    assert len(archive.archive_old(data, arch, today)) == 1
    assert archive.archive_old(data, arch, today) == []  # lần hai không còn gì để chuyển

    populate(config, interests, data, [105], no_sleep)  # cùng tháng 2026-08 hoặc kế bên
    before = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in arch.glob("*.json")}
    archive.archive_old(data, arch, today)
    after = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in arch.glob("*.json")}
    total_before = sum(len(v["days"]) for v in before.values())
    total_after = sum(len(v["days"]) for v in after.values())
    assert total_after == total_before + 1  # không mất ngày nào đã archive


def test_nothing_to_archive_leaves_files_untouched(config, interests, tmp_path, no_sleep):
    data, arch = tmp_path / "data", tmp_path / "archive"
    populate(config, interests, data, [0, 1, 30], no_sleep)
    snapshot = {p.name: p.read_bytes() for p in data.glob("*.json")}
    assert archive.archive_old(data, arch, date(2026, 12, 2)) == []
    assert {p.name: p.read_bytes() for p in data.glob("*.json")} == snapshot
    assert not arch.exists()
