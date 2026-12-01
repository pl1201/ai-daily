---
description: Viết nháp một bài học mới rồi cho phản biện độc lập (không bao giờ tự duyệt)
argument-hint: <track> <chủ đề>
---

Thêm bài học: $ARGUMENTS (track là một trong: ai-ml-foundations, llm-engineering, evaluation-stats, inference-optimization, mlops, devops-sre, linux-networking).

1. Dùng subagent `lesson-writer` viết nháp theo `docs/lessons-guide.md` (status: draft).
2. Dùng subagent `lesson-reviewer` để phản biện độc lập bản nháp; nó chỉ báo cáo.
3. Sửa các mục SAI, THIẾU, LỖI THỜI mà reviewer nêu (tự sửa hoặc giao lại lesson-writer), rồi cho reviewer đọc lại đến khi kết luận ĐẠT.
4. Chạy `make lessons-lint` và `make verify-sources`.
5. Báo tôi tóm tắt: những gì reviewer đã bắt được, điểm còn kém chắc. KHÔNG đổi sang `status: reviewed`; chỉ tôi duyệt.
