# ADR-0001: Công nghệ và nơi host

- Trạng thái: **Chấp nhận** (2026-12-01)
- Người quyết định: chủ dự án, theo SPEC.md

## Bối cảnh

Cần một bản tin + nơi học tự cập nhật mỗi sáng, chi phí 0 đồng, không thẻ, không backend, đọc chủ yếu trên điện thoại.
Máy cá nhân tối đa 8 GB VRAM nên không dựa vào suy luận chạy trên cloud.

## Các lựa chọn

| Phương án | Ưu | Nhược |
| --- | --- | --- |
| A. Actions + Pages, repo **public**, Python crawler + Astro | Miễn phí thật; không thẻ; lịch sử dữ liệu nằm trong git | Cron có thể trễ/bị tắt sau 60 ngày không hoạt động; mọi thứ công khai |
| B. Actions + Pages, repo **private** | Riêng tư | Gói Free không có Pages cho repo private; Actions trừ vào quota $12/tháng và bị chặn khi hết |
| C. Cloudflare Pages/Netlify + cron riêng | Không bị luật 60 ngày | Thêm tài khoản, thêm điểm hỏng; cron vẫn cần nơi chạy |
| D. Next.js/SSR + DB | Linh hoạt | Vi phạm "không backend, không DB" |

## Quyết định

**Phương án A.** Repo `pl1201/ai-daily` (tên có thể đổi, xem mục "Hệ quả"), **public**.

- Crawler: Python 3.12, uv, httpx, feedparser, pydantic.
- Web: Astro tĩnh + Pagefind; deploy bằng workflow Actions (không dùng build tự động của Pages, để không dính trần 10 build/giờ).
- Dữ liệu: JSON trong git (`data/`, giữ 90 ngày chi tiết, sau đó gộp `archive/`).
- Trạng thái cá nhân: localStorage + export/import JSON.
- Build và deploy nằm **trong cùng** `daily.yml` (commit bằng `GITHUB_TOKEN` không kích hoạt workflow khác).

## Hệ quả

- Không bao giờ commit dữ liệu riêng tư; không có chỗ cho thông tin cá nhân trong `config/` hoặc bài học.
- Phải theo dõi cron: trang `/status` hiện lần chạy gần nhất; runbook ghi cách bật lại cron sau khi bị tắt.
- Nếu đổi tên tài khoản/repo: sửa `site/astro.config.mjs` (`site`, `base`), User-Agent trong `crawler/http.py`, và các link trong docs.
- Dùng được lại cho agent: đường đi miễn phí còn lại là Ollama local (xem [ADR-0002](ADR-0002-agent-provider.md)).
