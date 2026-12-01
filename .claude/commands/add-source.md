---
description: Thêm một nguồn dữ liệu mới (kiểm tra điều khoản, adapter, fixture, test, đăng ký)
argument-hint: <tên nguồn hoặc URL>
---

Thêm nguồn dữ liệu: $ARGUMENTS

Làm đúng thứ tự (docs/flows.md mục 4.6):
1. Dùng subagent `source-scout` kiểm tra tài liệu và điều khoản hiện hành, cập nhật `docs/sources.md`. Nếu không còn miễn phí, cấm tự động hóa, cần thẻ hoặc không có RSS/API chính thức: dừng, ghi vào "Nguồn bị bỏ", báo tôi.
2. Lưu một phản hồi thật (cắt ngắn) vào `tests/fixtures/` và thêm route trong `tests/routing.py`.
3. Viết adapter trong `crawler/adapters/` từ mẫu `hackernews.py` hoặc `rss.py`; đăng ký trong `crawler/runner.py` (hoặc thêm một dòng vào `rss.feeds` nếu là RSS).
4. Viết test không gọi mạng trong `tests/test_adapters.py`: parse fixture, dữ liệu hỏng, cửa sổ thời gian.
5. Đăng ký trong `config/sources.yaml`, thêm nhãn hiển thị trong `site/src/lib/data.ts`.
6. Chạy `make lint`, `make test`, rồi chạy thật một lần (`make crawl` vào thư mục tạm) để thấy nguồn trả dữ liệu.
7. Cập nhật docs/flows.md nếu thêm luồng, CHANGELOG.md. Dùng subagent `code-reviewer` trước khi commit.
