# ADR-0008: Đồng bộ, buổi học dẫn đường, duyệt nội dung, theo dõi sức khỏe

- Trạng thái: **Chấp nhận** (2026-12-02)
- Liên quan: [ADR-0001](ADR-0001-stack-and-hosting.md) (không backend), [ADR-0006](ADR-0006-quant-section.md), [runbook](../runbook.md), [flows.md](../flows.md) mục 4.10-4.13

## Bối cảnh

Dự án đã đủ tính năng nhưng còn bốn điểm yếu khi dùng hằng ngày: (1) tiến độ chỉ nằm trong trình duyệt nên đổi máy hoặc xóa dữ liệu là mất; (2) bạn phải tự đi qua nhiều trang mỗi tối; (3) 107 bài nháp (35 bài học, 60 bài xác suất, 12 alpha) chờ duyệt mà không có công cụ; (4) site tĩnh nên nếu cron ngừng, trang vẫn hiện tin cũ mà không báo. Kiểm tra ngày 2026-12-02: `gh run list --event schedule` **rỗng** (cron chưa từng chạy theo lịch, mọi lần chạy đều là chạy tay) và chưa có secret Telegram nào.

## Quyết định

| # | Chủ đề | Quyết định | Lý do |
| --- | --- | --- | --- |
| 1 | Đồng bộ | Sao lưu/đồng bộ qua một **Gist** của chính bạn, gọi thẳng từ trình duyệt bằng token của bạn. Nội dung **mã hóa trong trình duyệt** (PBKDF2-SHA256 → AES-GCM) bằng cụm mật khẩu của bạn trước khi tải lên. Gộp theo hợp (union), không ghi đè | không cần backend (ADR-0001). Gist "bí mật" chỉ là không liệt kê công khai, ai có link vẫn đọc được, nên không được để nhật ký alpha ở dạng rõ |
| 2 | Token | Mặc định chỉ giữ token và cụm mật khẩu trong `sessionStorage` (mất khi đóng tab); "ghi nhớ trên thiết bị này" mới lưu vào `localStorage`. Token và cụm mật khẩu **không bao giờ** nằm trong file export hay trong bản sao lưu | `localStorage` dùng chung cho cả origin `pl1201.github.io`: mọi trang GitHub Pages khác của cùng tài khoản đọc được. Quyền token chỉ cần Gists |
| 3 | Giới hạn của gộp | Xóa không lan truyền: một mục đã xóa ở máy A có thể quay lại sau khi đồng bộ với máy B còn giữ nó | tránh thêm "bia mộ" (tombstone) phức tạp; ghi rõ cho người dùng |
| 4 | Buổi học dẫn đường | Trang `/quant/session` dựng danh sách bước theo tuần mẫu và tiến độ thật (tự nhận biết bước đã xong), có đồng hồ và tổng kết. Hàm dựng bước thuần, có test | bạn học 1-2 giờ mỗi tối, cần một đường đi rõ ràng |
| 5 | Duyệt nội dung | Trang `/duyet` cho từng bài nháp một danh sách tiêu chí để bạn tick (lưu trong localStorage) và sinh lệnh `make approve ARGS="loại:tên ..."`. **Chỉ lệnh do chính bạn chạy** mới đổi `draft` thành `reviewed` (kèm `last_verified`, có lint sau khi sửa); không có chế độ "duyệt tất cả" | quy tắc CLAUDE.md: chỉ chủ dự án duyệt |
| 6 | Sức khỏe | (a) Thanh cảnh báo trên Hôm nay khi dữ liệu cũ quá 30 giờ; (b) đếm số ngày liên tiếp một nguồn lỗi, hiện ở /status và cảnh báo trong tin Telegram khi ≥ 3 ngày; (c) `make health` kiểm dữ liệu, lần chạy theo lịch, secret | cron tắt thì mọi workflow theo lịch cùng tắt, nên không thể tự cứu từ bên trong Actions; cần cảnh báo ở phía người xem và công cụ kiểm tra chủ động |
| 7 | Hoãn | Dữ liệu giá thật cho thư viện alpha | chưa có nguồn miễn phí đã kiểm chứng điều khoản; dữ liệu giá thường cấm phân phối lại, mà repo là public |

## Hệ quả

- Bản sao lưu mã hóa mất cụm mật khẩu là **không khôi phục được**; dữ liệu cục bộ vẫn nguyên.
- Đồng bộ qua Gist **chưa được kiểm chứng với GitHub thật** (chỉ có test với `fetch` giả). CORS đã kiểm: `api.github.com` trả `Access-Control-Allow-Origin: *` cho preflight của POST/PATCH với `Authorization`.
- Tài liệu GitHub liệt kê quyền "Gists: write" cho token tinh chỉnh nhưng không có dòng cho đọc Gist; nếu token tinh chỉnh không đọc được, dùng token classic với scope `gist`.
- `make health` dùng `gh`; không có `gh` thì chỉ kiểm phần cục bộ.
