# ADR-0004: Offline, tìm kiếm và PWA

- Trạng thái: **Chấp nhận** (2026-12-01)

## Bối cảnh

Bạn đọc chủ yếu trên điện thoại buổi sáng, đôi khi mất mạng (tàu, thang máy). Site tĩnh, không backend, không đăng nhập. Cần: cài lên màn hình chính, mở được trang Hôm nay và bài học của ngày khi offline, tìm kiếm trong bài học/thuật ngữ/tin đã lưu trữ.

## Các lựa chọn

| Phần | Lựa chọn | Lý do chọn/bỏ |
| --- | --- | --- |
| Tìm kiếm | **Pagefind** (chỉ mục sinh lúc build, chạy phía trình duyệt) | không server, tải theo mảnh nhỏ; truy vấn tiếng Việt có dấu đã được kiểm bằng Playwright (truy vấn không dấu chưa được kiểm); Lunr/FlexSearch phải tự dựng chỉ mục và nạp cả chỉ mục; Algolia/Typesense cần dịch vụ ngoài |
| Offline | **Service worker tự viết** (sinh bằng endpoint Astro) | cần kiểm soát chính xác chiến lược cho vài trang; thêm plugin PWA là thêm phụ thuộc và hành vi khó đoán |
| Chiến lược HTML | mạng trước, rơi về cache, rồi `/offline` | luôn thấy bản mới khi có mạng; bản cache khi mất mạng |
| Chiến lược tài nguyên | trả cache ngay, cập nhật nền (stale-while-revalidate) | nhanh, tự làm tươi |
| Nạp sẵn | trang Hôm nay gửi `postMessage` yêu cầu nạp sẵn bài học của ngày và `content.json` | service worker không biết bài nào là bài hôm nay; trang biết |
| Phiên bản cache | tên cache chứa thời điểm build; kích hoạt thì xóa cache cũ | tránh phục vụ nội dung cũ vô hạn |
| Trạng thái cá nhân | `localStorage`, xuất/nhập JSON | không đăng nhập; chấp nhận không đồng bộ thiết bị |

## Quyết định

Pagefind + service worker tối giản + manifest sinh lúc build, kiểm thử bằng Playwright trên bản build thật (offline thật bằng `context.setOffline`).

## Hệ quả

- **Chỉ mục Pagefind chỉ có ở bản build**, không có ở `npm run dev` (trang tìm kiếm báo rõ điều đó).
- Chỉ trang đã mở (hoặc được nạp sẵn) mới có khi offline; trang lạ rơi về `/offline`.
- Service worker chỉ chạy trên HTTPS hoặc `localhost`; GitHub Pages là HTTPS nên đủ.
- iOS: cài từ Safari bằng "Thêm vào Màn hình chính"; giới hạn lưu trữ của iOS có thể xóa cache sau thời gian không dùng (không kiểm chứng được trong môi trường phát triển này).
- Phải nhớ cập nhật danh sách `SHELL` trong [`sw.js.ts`](../../site/src/pages/sw.js.ts) nếu đổi trang cốt lõi.
