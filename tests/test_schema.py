import json

import pytest

from crawler import schema_gen, storage
from crawler.runner import build_adapters, run
from tests.conftest import NOW, make_mock_client, routing_handler


def test_committed_schema_matches_models():
    """Sửa model mà quên chạy `make schema` thì test này đỏ."""
    for filename, expected in schema_gen.render().items():
        committed = (schema_gen.SCHEMA_DIR / filename).read_text(encoding="utf-8")
        assert committed == expected, f"{filename} cũ: chạy `make schema`"


def test_invalid_payload_is_rejected_and_nothing_is_written(config, tmp_path, no_sleep):
    adapters = build_adapters(config, sleep=no_sleep)
    day = run(config, make_mock_client(routing_handler()), tmp_path, adapters=adapters, now=NOW)
    day.sections.dev_news[0].url = "ftp://khong-hop-le"  # bypass validate-on-assignment
    with pytest.raises(storage.SchemaError):
        storage.write_day(tmp_path, day)
    assert not list(tmp_path.glob("*.json"))


def test_written_file_roundtrips_and_is_utf8(config, tmp_path, no_sleep):
    adapters = build_adapters(config, sleep=no_sleep)
    day = run(config, make_mock_client(routing_handler()), tmp_path, adapters=adapters, now=NOW)
    path = storage.write_day(tmp_path, day)
    text = path.read_text(encoding="utf-8")
    assert "điểm" in text  # không bị escape \uXXXX, đọc diff trong git được
    assert json.loads(text)["schema_version"] == 1
    assert not list(tmp_path.glob("*.tmp"))
