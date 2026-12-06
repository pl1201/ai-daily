"""Lưu abstract đầy đủ (ADR-0010): lấy từ adapter, không vào file ngày, ghi jsonl không trùng."""

import json

from crawler import abstracts, storage
from crawler.adapters.arxiv import Arxiv, ArxivQuant
from crawler.models import DailyData
from crawler.runner import build_adapters, run
from tests.conftest import NOW, make_mock_client
from tests.routing import make_handler


def do_run(config, interests, tmp_path, no_sleep):
    config = {**config, "http": {**config["http"], "retries": 0}}
    return run(
        config,
        make_mock_client(make_handler()),
        tmp_path,
        interests,
        adapters=build_adapters(config, sleep=no_sleep),
        now=NOW,
    )


def test_adapter_giu_abstract_day_du_ma_summary_van_ngan(config, no_sleep):
    items = Arxiv(config["sources"]["arxiv"], retries=0, sleep=no_sleep).fetch(
        make_mock_client(make_handler()), NOW
    )
    assert items and all(len(i._abstract or "") > len(i.summary) for i in items[:5])
    assert all(len(i.summary) <= 300 for i in items)
    quant = ArxivQuant(config["sources"]["arxiv_quant"], retries=0, sleep=no_sleep).fetch(
        make_mock_client(make_handler()), NOW
    )
    assert quant and all((i._abstract or "").strip() for i in quant), (
        "đường feed dự phòng cũng lấy được abstract"
    )


def test_abstract_khong_nam_trong_file_ngay(config, interests, tmp_path, no_sleep):
    day = do_run(config, interests, tmp_path, no_sleep)
    path = storage.write_day(tmp_path, day)
    raw = path.read_text(encoding="utf-8")
    assert "_abstract" not in raw and '"abstract"' not in raw
    DailyData.model_validate_json(raw)  # schema nghiêm ngặt vẫn hợp lệ


def test_ghi_jsonl_chi_paper_da_vao_ban_tin_va_khong_trung(config, interests, tmp_path, no_sleep):
    day = do_run(config, interests, tmp_path / "data", no_sleep)
    out = tmp_path / "abstracts"
    path, added = abstracts.append(out, day)
    assert path.name == f"{day.date.isoformat()[:7]}.jsonl" and added > 0
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == added
    selected = {i.id for i in day.sections.papers} | {
        i.id for i in day.sections.quant if i.source == "arxiv_quant"
    }
    assert {r["id"] for r in rows} <= selected, "chỉ lưu paper đã vào bản tin"
    assert all(
        set(r) == {"id", "url", "title", "source", "date", "abstract"}
        and len(r["abstract"]) >= abstracts.MIN_CHARS
        for r in rows
    )
    _, again = abstracts.append(out, day)
    assert again == 0, "chạy lại cùng ngày không ghi trùng"
    assert len(path.read_text(encoding="utf-8").splitlines()) == added


def test_dong_hong_trong_file_cu_khong_lam_hong(tmp_path, config, interests, no_sleep):
    day = do_run(config, interests, tmp_path / "data", no_sleep)
    out = tmp_path / "abstracts"
    out.mkdir()
    (out / f"{day.date.isoformat()[:7]}.jsonl").write_text("không phải json\n", encoding="utf-8")
    _, added = abstracts.append(out, day)
    assert added > 0
