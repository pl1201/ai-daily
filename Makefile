# Học mỗi ngày. Chạy `make help` để xem lệnh.
# Windows: dùng Git Bash (đi kèm Git for Windows) để chạy make.
.DEFAULT_GOAL := help
.PHONY: help setup crawl sample dev build test lint fmt schema

# uv trên một số máy Windows/proxy cần kho chứng chỉ hệ thống để tải gói.
export UV_SYSTEM_CERTS ?= 1
PY := uv run python

help:  ## Liệt kê lệnh
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*## /\t/'

setup:  ## Cài Python (uv) và Node deps
	uv sync
	cd site && npm install

crawl:  ## Chạy crawler thật, ghi data/<hôm nay>.json (cần mạng; dùng GITHUB_TOKEN nếu có)
	$(PY) -m crawler

sample:  ## Sinh lại dữ liệu mẫu offline trong tests/sample-data (từ fixture, không cần mạng)
	$(PY) -m crawler.sample

dev:  ## Chạy site local với dữ liệu mẫu, không cần mạng
	cd site && DATA_DIR=../tests/sample-data npm run dev

build:  ## Build site (đọc DATA_DIR, mặc định data/)
	cd site && npm run build

test:  ## pytest (không mạng)
	$(PY) -m pytest -q

lint:  ## ruff
	uv run ruff check .
	uv run ruff format --check .

fmt:  ## Tự sửa format
	uv run ruff check . --fix
	uv run ruff format .

schema:  ## Sinh lại schema/*.json từ model pydantic
	$(PY) -m crawler.schema_gen
