# ADR-0002: Provider cho agent biên tập

- Trạng thái: **Chấp nhận** (2026-12-01), mở để xem lại
- Thay thế phần "GitHub Models" của SPEC mục 8.1

## Bối cảnh

SPEC đề xuất GitHub Models gọi từ Actions. Kiểm tra tài liệu hiện hành ngày 2026-12-01: trang chính thức ghi
**"GitHub Models has been retired"**; từ 2026-07-30 playground, catalog, inference API và BYOK không còn cho bất kỳ khách hàng nào.
Quy tắc mục 3.2 của SPEC: thứ gì không còn miễn phí thì báo và bỏ.

## Các lựa chọn

| Phương án | Miễn phí, không thẻ | Chạy trong Actions | Ghi chú |
| --- | --- | --- | --- |
| GitHub Models | Không còn | — | Đã ngừng |
| **Ollama local** (`make crawl` trên máy bạn) | Có | Không | Model nhỏ 3B–8B lượng tử hóa chạy được trên 8 GB VRAM; chất lượng tiếng Việt cần đo bằng bộ đánh giá 20 item |
| API miễn phí của bên thứ ba (ví dụ gói free của nhà cung cấp LLM) | Cần đăng ký, điều khoản/hạn mức hay đổi | Có thể, qua secret | Chưa kiểm tra; không đưa vào mặc định |
| Không dùng agent | Có | Có | Luôn là chế độ dự phòng |

## Quyết định

1. Agent **mặc định TẮT** (`AGENT_PROVIDER=none`). Mọi thứ hoạt động đầy đủ với tóm tắt mặc định.
2. Provider là interface `Provider.complete(prompt) -> str`, chọn bằng biến môi trường `AGENT_PROVIDER`.
   Giai đoạn 5 chỉ hiện thực `none` và `ollama`.
3. Agent chạy **local**, không trong Actions. Quy trình: `make crawl AGENT_PROVIDER=ollama` ghi `data/YYYY-MM-DD.json`
   có thêm trường agent, bạn commit và push. Khi bước cron trên Actions chạy, nó sinh dữ liệu **không có agent**
   và không ghi đè phần agent đã có của cùng ngày (cơ chế merge chi tiết ở `docs/agent.md`, Giai đoạn 5).
4. Nếu sau này muốn thêm provider cloud miễn phí, kiểm tra lại điều khoản bằng `source-scout`, ghi ADR mới.

## Hệ quả

- Sản phẩm không phụ thuộc agent: test bắt buộc kiểm tra mọi đường rơi về tóm tắt mặc định.
- Dòng "Vì sao đáng đọc" chỉ xuất hiện ở những ngày bạn chạy agent local; giao diện phải đẹp khi thiếu dòng này.
- **Cần bạn quyết định ở Giai đoạn 5:** có muốn thêm provider cloud free-tier không (cần bạn tự đăng ký tài khoản).
