# ADR-0009: Mục "Đào sâu" (học AI bằng AI)

- Trạng thái: **Chấp nhận** (2026-12-04)
- Thiết kế: [dao-sau.md](../dao-sau.md). Luồng: [flows.md](../flows.md) mục 4.14

## Bối cảnh

Site dạy theo chiều rộng (một bài mỗi ngày). Chủ dự án muốn thêm cách học theo chiều sâu: chọn một chủ đề hẹp, đọc paper, hỏi gia sư AI tới khi tự giải thích được, đọc mã nguồn thật, tự cài lại bản nhỏ, viết bài phân tích công khai.

## Quyết định (chủ dự án chốt 2026-12-04)

| # | Chủ đề | Quyết định |
| --- | --- | --- |
| 1 | Phạm vi | Cả AI/ML lẫn Quant (`domain: ai` hoặc `quant`) |
| 2 | Gia sư | **Chỉ prompt sao chép** sang chatbot người dùng đang dùng. Site không gọi API AI nào (ADR-0001, ADR-0002) |
| 3 | Nhịp | Một gói mỗi 2-3 tuần, 5 chặng: bản đồ, hỏi gia sư, đọc mã, tự cài lại, viết và chia sẻ |
| 4 | Nội dung gói | `deepdives/<slug>.md` + `deepdives/<slug>_solution.py`. Paper và link mã phải kiểm chứng trước (ghi trong front-matter); link mã ghim vào một commit cố định để số dòng không lệch. Lời giải mẫu tự kiểm bằng `assert`, CI chạy. Luôn `draft` |
| 5 | Dữ liệu cá nhân | Tiến độ, nhật ký (có mục "gia sư AI sai ở đâu"), bản nháp bài viết, gói tự tạo từ paper hằng ngày: localStorage `ai-daily:deep:v1`, đi kèm đồng bộ Gist mã hóa (ADR-0008) |
| 6 | Không bịa | Prompt yêu cầu gia sư chỉ ra mục/công thức/bảng trong paper cho mỗi khẳng định và nói "không chắc" khi không chắc. Gói tạo từ paper hằng ngày chỉ dùng metadata (tiêu đề, tóm tắt, link), không dùng AI để sinh nội dung |

## Hệ quả

- `make deepdive-lint` (cũng nằm trong `make lint` và CI) kiểm cấu trúc gói và chạy lời giải mẫu.
- `verify_sources` kiểm cả link trong gói.
- Câu chuyện truyền cảm hứng cho mục này có chi tiết chưa kiểm chứng; site không nhắc tới nó.
