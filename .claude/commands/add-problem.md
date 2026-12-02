---
description: Thêm một bài xác suất mới kèm mô phỏng Monte Carlo (luôn draft); đối số "<chủ đề> <độ khó 1-5>"
argument-hint: <chủ đề> <độ khó>
---

Thêm một bài xác suất mới cho mục Quant. Đối số: `$ARGUMENTS` (chủ đề rồi độ khó 1-5, ví dụ `martingale 3`).

1. Kiểm tra đối số: chủ đề phải là một trong conditional-bayes, indicator-expectation, order-statistics, random-walk, martingale, markov-chain, brainteaser, statistics; độ khó 1-5. Sai thì hỏi lại, đừng đoán.
2. Giao cho subagent `quant-problem-writer` viết bài (đề MỚI, luôn `draft`, kèm `<slug>_sim.py`). Nói rõ chủ đề, độ khó, và danh sách slug đã có để tránh trùng (`ls quant/problems/*.md`).
3. Sau khi nó xong, tự chạy lại để không tin báo cáo: `uv run python -m crawler.quant_problems`, `uv run python -m crawler.quant_sim` (cả kho phải xanh), `uv run python -m pytest tests/test_quant.py -q`.
4. Cho subagent `lesson-reviewer` đọc độc lập bài mới: nó chạy lại mô phỏng và kiểm từng bước lời giải.
5. Tóm tắt cho chủ dự án: tên bài, đáp án, kết quả mô phỏng, các điểm reviewer nêu. **Không** đổi `draft` thành `reviewed`: chỉ chủ dự án duyệt (xem flows 4.8).
