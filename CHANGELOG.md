# Changelog

## [Chưa phát hành]

### Giai đoạn 1 – Khung chạy được (2026-12-01)

- Crawler Python: `crawler/` với adapter Hacker News (Algolia) và GitHub Search, HTTP client có retry/backoff/`Retry-After`,
  khử trùng lặp theo URL, xếp hạng tối giản, "sao tăng nhanh" so với ngày trước, ghi JSON nguyên tử sau khi validate schema.
- `schema/daily.schema.json`, `schema/index.schema.json` sinh từ model pydantic (`make schema`).
- Site Astro: trang Hôm nay (`/`, `/today`) và Trạng thái (`/status`), mobile-first, dark mode; build được cả khi chưa có dữ liệu.
- `daily.yml` (cron 06:07 giờ VN → crawl → commit dữ liệu → build → deploy Pages) và `ci.yml` (ruff, pytest, build site).
- 32 test không gọi mạng, dùng fixture lấy từ phản hồi thật của HN và GitHub.
- `Makefile`: `setup crawl sample dev build test lint fmt schema`.
- Đã chạy thử crawler với mạng thật: HN 50 item, GitHub 34 item, file qua schema.
- Phát hiện: `httpx` không tin chứng chỉ của máy này → dùng `truststore`; lỗi chứng chỉ không retry.
- **Chưa làm / chưa kiểm tra:** `daily.yml` chưa chạy thật vì chưa push (không thể xác nhận cron, quyền ghi và deploy Pages
  cho tới lần chạy đầu trên GitHub). Chưa chạy `make dev` trên trình duyệt thật (mới kiểm tra HTML sinh ra).

### Giai đoạn 0 – Thiết kế (2026-12-01)

- Thêm `SPEC.md`, `CLAUDE.md`.
- Thêm `docs/architecture.md`, `docs/flows.md` (6 luồng), `docs/data-schema.md`, `docs/sources.md` (đã kiểm tra nguồn ngày 2026-12-01).
- Thêm ADR-0001 (stack và hosting), ADR-0002 (provider agent), ADR-0003 (chọn và bỏ nguồn).
- Phát hiện khi kiểm tra: **GitHub Models đã ngừng từ 2026-07-30** → agent chỉ chạy local bằng Ollama;
  Anthropic và Meta AI không có RSS chính thức → bỏ.
