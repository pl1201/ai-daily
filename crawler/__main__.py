"""CLI: `python -m crawler` (hoặc `make crawl`). Ghi data/<hôm nay giờ VN>.json."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

import yaml

from crawler import abstracts, http, storage
from crawler.agent import editor as agent_editor
from crawler.agent.providers import ProviderError, make_provider
from crawler.pipeline.rank import load_interests
from crawler.runner import AllSourcesFailed, load_content, run

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="crawler")
    parser.add_argument("--config", default=str(ROOT / "config" / "sources.yaml"))
    parser.add_argument("--interests", default=str(ROOT / "config" / "interests.yaml"))
    parser.add_argument("--data-dir", default=os.environ.get("DATA_DIR", "data"))
    parser.add_argument("--trigger", choices=["schedule", "manual", "local"], default="local")
    args = parser.parse_args(argv)
    sys.stderr.reconfigure(
        encoding="utf-8", errors="replace"
    )  # log tiếng Việt trên console Windows
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    logging.getLogger("httpx").setLevel(logging.WARNING)  # không in từng request (ồn, lộ query)
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    data_dir = Path(args.data_dir)
    client = http.make_client(config["user_agent"], config.get("http", {}).get("timeout_s", 20))
    try:
        with client:
            interests = load_interests(Path(args.interests))
            try:
                provider = make_provider()
            except ProviderError as exc:
                logging.warning("Agent tắt do cấu hình lỗi: %s", exc)
                provider = None
            day = run(
                config,
                client,
                data_dir,
                interests,
                content=load_content(),
                agent=provider,
                agent_max_calls=int(os.environ.get("AGENT_MAX_CALLS", "2")),
                trigger=args.trigger,
            )
            # Chạy lại cùng ngày (ví dụ cron trên Actions) không được xóa phần agent đã chạy local.
            if agent_editor.carry_over(storage.load_day(data_dir, day.date), day):
                logging.info("Giữ lại phần agent của lần chạy trước trong cùng ngày.")
        path = storage.write_day(data_dir, day)
    except AllSourcesFailed as exc:
        logging.error("Tất cả nguồn lỗi: %s", exc)
        return 1
    except storage.SchemaError as exc:
        logging.error("Dữ liệu sai schema, không ghi file: %s", exc)
        return 2

    # Abstract đầy đủ của paper đã vào bản tin (ADR-0010). Lỗi ở đây không được làm hỏng lần chạy.
    try:
        abs_path, added = abstracts.append(
            Path(os.environ.get("ABSTRACTS_DIR", data_dir.parent / "abstracts")), day
        )
        logging.info("abstract: thêm %d dòng vào %s", added, abs_path.name)
    except OSError as exc:
        logging.warning("không ghi được abstract: %s", exc)

    summary = {n: (s.status, s.count) for n, s in day.sources.items()}
    logging.info("Đã ghi %s | nguồn: %s", path, summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
