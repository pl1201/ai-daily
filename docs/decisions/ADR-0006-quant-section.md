# ADR-0006: Mục Quant

- Trạng thái: **Chấp nhận** (2026-12-02), thay đổi khi từng bước Q1-Q8 hoàn thành
- Đặc tả: [`QUANT.md`](../../QUANT.md). Tài liệu dùng: [quant.md](../quant.md)

## Bối cảnh

Chủ dự án ôn thi WorldQuant theo lộ trình 23/11/2026 - 23/5/2027, cần một khu riêng `/quant` bám lộ trình: việc tối nay, bài xác suất có mô phỏng kiểm chứng, thi thử, bài học quant, nhật ký alpha, tin quant. Repo là **public** và không có backend.

## Quyết định

| # | Chủ đề | Quyết định | Lý do |
| --- | --- | --- | --- |
| 1 | Bài học quant và lịch AI/Ops | Phân biệt bằng **track**: 5 track `quant-*` (`QUANT_TRACKS`) tách khỏi 7 track AI/vận hành (`TRACKS`); `domain` chỉ là thuộc tính suy ra từ track, không phải trường front-matter (không thể mâu thuẫn). Bài quant **không** vào lịch xoay vòng `lesson_of_the_day`, chỉ hiện ở `/tracks` và bài học trực tiếp | giữ nhịp một bài AI/Ops mỗi ngày; nếu vào lịch, 5 track mới chiếm 5/12 lượt |
| 2 | Dữ liệu công khai | `quant/plan.yaml` và bài xác suất công khai. Tiến độ, thẻ ôn tập, điểm thi thử và nhật ký alpha **chỉ ở localStorage** (`ai-daily:quant:v1`) và không bao giờ vào repo | repo public; nhật ký alpha là tài sản trí tuệ cá nhân |
| 3 | WorldQuant BRAIN | Không kết nối, không tự động hóa, không scrape. **Không đọc cả tài liệu của BRAIN**: track "Alpha trên BRAIN" là khung bài có sẵn mục và chỗ để chủ dự án tự dán nội dung kèm link và ngày kiểm tra | `QUANT.md`: "mọi thứ liên quan BRAIN đều nhập tay"; chưa có sự đồng ý rõ cho việc đọc |
| 4 | Kết quả mô phỏng | Commit `quant/problems/_results.json` do `make verify-problems --write` sinh; CI chạy lại và so sánh. Seed cố định; mỗi script trả ước lượng và sai số chuẩn; fail nếu lệch quá 4 sai số chuẩn | mỗi lần build không phải chạy 60 mô phỏng; kết quả tái lập được |
| 5 | Telegram 19:30 | Workflow lịch riêng (`27 12 * * *` UTC, khoảng 19:27-19:45 giờ VN), nội dung chỉ từ `plan.yaml` và bài của ngày chọn xác định theo ngày; không có tiến độ | Actions không thấy localStorage |
| 6 | Báo cáo tuần | Đọc file JSON export do chủ dự án đặt ở `private/` (gitignore) nếu có; không có thì nói rõ không thấy số liệu cá nhân | tiến độ nằm trong trình duyệt |
| 7 | Mất dữ liệu trình duyệt | Nhắc xuất JSON mỗi Chủ nhật; cảnh báo nếu quá 7 ngày chưa xuất | Safari/iOS có thể xóa dữ liệu web khi không dùng |
| 8 | Điều hướng điện thoại | Thêm "Quant" vào thanh điều hướng chính; chuyển "Đã lưu" xuống chân trang; phím tắt `q` | thanh đã đầy ở 6 mục |

## Hệ quả

- `crawler/lessons.py` và `site/src/lib/schedule.ts` giữ `TRACKS` (lịch) và `ALL_TRACKS` (hiển thị) giống nhau; golden `schedule.json` không đổi vì lịch chỉ dùng `TRACKS`.
- Thêm `tests/golden/quant_plan.json` để Python và TypeScript tính cùng việc tối nay, mốc và bài của ngày.
- File ngày có thêm `sections.quant` (mặc định rỗng); `schema_version` giữ nguyên vì thay đổi cộng thêm.
- Thêm `numpy` vào nhóm phụ thuộc `quant` của uv (nằm trong `dev` nên CI và test dùng được).
- Mục `mock` nằm trong `quant/plan.yaml` (một nguồn cấu hình). Tin quant dùng category `quant` và mục `sections.quant` tùy chọn; kiểm link bỏ qua WorldQuant (không kết nối kể cả để kiểm link).
- Mô phỏng chỉ kiểm chứng được đáp án **số**; lời giải và gợi ý vẫn cần người duyệt, nên mọi bài mặc định `status: draft`.
- Đề phải viết mới, không chép từ sách có bản quyền (xem [quant.md](../quant.md) mục Bản quyền).
