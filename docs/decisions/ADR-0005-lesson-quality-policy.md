# ADR-0005: Chính sách chất lượng bài học

- Trạng thái: **Chấp nhận** (2026-12-01)

## Bối cảnh

Bài học là phần quan trọng nhất và cũng dễ sai nhất: nội dung kỹ thuật do AI viết có thể trôi chảy mà sai (số liệu, ID paper, API). SPEC cấm bịa và bắt mọi khẳng định có nguồn, nhưng người đọc không thể tự soi từng câu.

## Quyết định

1. **Nguồn bắt buộc và kiểm bằng máy.** Mỗi bài cần ≥ 1 nguồn chính thức; paper xếp mới nhất trước và có `published`. `make lessons-lint` chặn thiếu sót (chạy trong CI).
2. **Kiểm chứng nguồn bằng máy.** `make verify-sources` kiểm link còn sống và, với mỗi paper arXiv, ID tồn tại, tiêu đề khớp, ngày v1 khớp, bằng **một** request tới API chính thức. Chạy hằng tuần ở `link-check.yml`. Lần đầu nó đã bắt một ngày sai do chính tác giả bài viết ghi nhầm.
3. **Mã phải chạy và kết quả phải thật.** Mỗi ví dụ chạy được trên CPU/GPU nhỏ; phần "Kết quả khi chạy" là kết quả thực. `make lessons-run` chạy lại mọi khối mã và so với kết quả đã ghi (cả 30 bài khớp). Ví dụ nhắc rõ khi dữ liệu là tổng hợp hoặc môi trường (Docker, Kubernetes) không có để chạy.
4. **Khẳng định trích từ abstract thật.** Số liệu của paper chỉ viết sau khi đọc abstract trả về từ arXiv API; chỗ nào trí nhớ sai (ví dụ quy mô mô hình của GPTQ) đã được sửa theo nguồn.
5. **Preprint mới ghi `note`**: "Preprint mới, chưa bình duyệt", chỉ mô tả điều abstract nói.
6. **Luôn `status: draft`** cho tới khi chủ dự án duyệt; site hiện nhãn và cảnh báo. `reviewed` bắt buộc có `last_verified`.
7. **Phản biện độc lập**: subagent `lesson-reviewer` (chỉ đọc, không sửa) đối chiếu từng khẳng định với nguồn.

## Hệ quả

- **Cả 30 bài đang là bản nháp.** Máy kiểm tra được cấu trúc, link, paper và mã; **không** kiểm tra được mọi khẳng định kỹ thuật. Việc đó cần bạn đọc và/hoặc chạy `/review-lessons` trước khi chuyển `reviewed`.
- Một vài tuyên bố dựa vào kiến thức nền không có trong abstract (ví dụ "Chinchilla 70B huấn luyện trên khoảng 1,4 nghìn tỉ token") được ghi kèm lời nhắc đối chiếu bảng trong paper.
- Bài cũ đi theo thời gian: `last_verified` và `link-check.yml` là cơ chế phát hiện, không phải bảo đảm.
