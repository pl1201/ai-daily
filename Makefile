# Học mỗi ngày. Chạy `make help` để xem lệnh.
# Windows: dùng Git Bash (đi kèm Git for Windows) để chạy make.
.DEFAULT_GOAL := help
.PHONY: help setup crawl sample dev build test lint fmt schema lessons-lint lessons-run verify-sources papers agent-eval agent-eval-score verify-problems quant-lint quant-report quant-evening alpha-lab health approve deepdive-lint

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

test:  ## pytest + test của site (node --test), không mạng
	$(PY) -m pytest -q
	cd site && node --test "tests/*.test.ts"

lint:  ## ruff + kiểm tra bài học, lộ trình và bài xác suất
	uv run ruff check .
	uv run ruff format --check .
	$(PY) -m crawler.lessons
	$(PY) -m crawler.quant
	$(PY) -m crawler.quant_problems
	$(PY) -m crawler.alphas
	$(PY) -m crawler.deepdives --no-run

fmt:  ## Tự sửa format
	uv run ruff check . --fix
	uv run ruff format .

schema:  ## Sinh lại schema/*.json từ model pydantic
	$(PY) -m crawler.schema_gen

lessons-lint:  ## Kiểm tra front-matter, mục, quiz, prerequisite của bài học và thuật ngữ
	$(PY) -m crawler.lessons

lessons-run:  ## Chạy mã trong bài học và đối chiếu với kết quả đã ghi (cần uv; mất vài phút)
	$(PY) -m crawler.run_lesson_code

verify-sources:  ## Kiểm chứng link và paper arXiv trong sources của bài học (cần mạng)
	$(PY) -m crawler.verify_sources

papers:  ## Tìm paper mới nhất: make papers Q="speculative decoding"
	$(PY) -m crawler.arxiv_search "$(Q)" --abstracts

agent-eval:  ## Chạy agent trên 20 mục mẫu (cần AGENT_PROVIDER=ollama và OLLAMA_MODEL), tạo file nhãn để bạn chấm
	$(PY) -m crawler.agent.evaluate run

agent-eval-score:  ## In tỉ lệ đạt theo nhãn bạn đã chấm
	$(PY) -m crawler.agent.evaluate score

verify-problems:  ## Chạy mô phỏng Monte Carlo của mọi bài xác suất và so với đáp án; ARGS=--write để cập nhật _results.json
	$(PY) -m crawler.quant_sim $(ARGS)

quant-lint:  ## Kiểm tra quant/plan.yaml và front-matter các bài xác suất (không chạy mô phỏng)
	$(PY) -m crawler.quant
	$(PY) -m crawler.quant_problems
	$(PY) -m crawler.alphas

quant-report:  ## Số liệu Quant của tuần từ file export trong private/ (chỉ in số lượng)
	$(PY) -m crawler.quant_report $(ARGS)

quant-evening:  ## In tin Telegram "Quant tối nay" ra màn hình (không gửi)
	$(PY) -m crawler.notify.quant_evening --print

alpha-lab:  ## Lint thư viện alpha và so dấu vân tay trên dữ liệu giả; ARGS=--write để cập nhật _fingerprints.json
	$(PY) -m crawler.alphas $(ARGS)

health:  ## Kiểm tra sức khỏe: dữ liệu, lần chạy theo lịch, secret Telegram (cần gh); ARGS=--strict để thoát mã 1 khi có lỗi
	$(PY) -m crawler.health $(ARGS)

approve:  ## CHỈ chủ dự án chạy: make approve ARGS="lesson:track/ten problem:slug alpha:slug" (thêm --dry-run để xem trước)
	$(PY) -m crawler.approve $(ARGS)

deepdive-lint:  ## Kiểm gói Đào sâu và chạy lời giải mẫu (ADR-0009)
	$(PY) -m crawler.deepdives
