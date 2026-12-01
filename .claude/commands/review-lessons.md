---
description: Cho phản biện độc lập các bài học còn là bản nháp và tổng hợp kết quả
argument-hint: "[track hoặc slug, bỏ trống = mọi bài nháp]"
---

Phản biện bài học: $ARGUMENTS

1. Chạy `make lessons-lint` và `make verify-sources`; ghi kết quả.
2. Liệt kê bài `status: draft` (lọc theo tham số nếu có). Với mỗi bài, dùng subagent `lesson-reviewer` (có thể chạy song song vài bài một lúc).
3. Tổng hợp thành bảng: bài, số SAI/THIẾU/LỖI THỜI, kết luận ĐẠT/CẦN SỬA, những khẳng định không kiểm chứng được.
4. Không tự sửa và không đổi trạng thái; chỉ báo cáo. Hỏi tôi bài nào cần sửa tiếp.
