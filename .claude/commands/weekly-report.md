---
description: Tóm tắt tuần qua: số ngày chạy thành công, nguồn lỗi, bài đã học
---

Tạo báo cáo tuần (7 ngày gần nhất) từ dữ liệu trong repo, không bịa:

1. Đọc `data/index.json` và các `data/YYYY-MM-DD.json` của 7 ngày: số ngày có dữ liệu so với 7, số item mỗi ngày, nguồn nào `failed` bao nhiêu lần (và thông điệp lỗi hay gặp).
2. `gh run list --workflow daily --limit 10`: số lần chạy thành công/thất bại, thời lượng.
3. Bài học đã lên lịch trong tuần (`lesson_of_the_day` từng ngày) và bài nào vẫn là bản nháp.
4. **Quant:** chạy `uv run python -m crawler.quant_report` (đọc file export JSON mới nhất trong `private/`; thư mục này đã gitignore). In ra số bài xác suất đã làm trong tuần, điểm thi thử, số alpha đã ghi và đã qua. Không thấy file thì nói rõ là không có số liệu cá nhân và nhắc xuất JSON ở /quant. **Không** in biểu thức hay ý tưởng alpha ra báo cáo, và không commit file trong `private/`.
5. Streak, tiến độ quiz và ôn tập nằm trong trình duyệt của tôi nên bạn KHÔNG thấy được: nói rõ điều này, đừng bịa số.
6. Nêu 3 việc nên làm (nguồn hay lỗi cần xem lại, ngày thiếu dữ liệu, bài nháp cần duyệt).
