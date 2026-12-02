# ADR-0007: Thư viện alpha và giao diện học thuật

- Trạng thái: **Chấp nhận** (2026-12-02)
- Liên quan: [ADR-0006](ADR-0006-quant-section.md), [quant.md](../quant.md), [flows.md](../flows.md) mục 4.9

## Bối cảnh

Chủ dự án muốn mục Quant có phần **tổng hợp alpha kèm giải thích** (phục vụ luyện WorldQuant BRAIN) và muốn giao diện **theo phong cách học thuật**.

Hai ràng buộc đã có: (1) dự án không đọc, không kết nối, không scrape WorldQuant BRAIN (ADR-0006); (2) không chép nội dung có bản quyền (CLAUDE.md).

Khi tìm nguồn công khai, tôi đọc bài *101 Formulaic Alphas* (Kakushadze, arXiv:1601.00991). Phụ lục B của bài ghi: "WorldQuant LLC retains all rights, title and interest in and to the formulae and code included in Appendix A hereof and any and all copyrights therefor." Tức 101 công thức đó **không được chép** vào repo public.

## Quyết định

| # | Chủ đề | Quyết định | Lý do |
| --- | --- | --- | --- |
| 1 | Nguồn của thư viện | Tự viết các alpha từ **ý tưởng phổ biến** (đảo chiều ngắn hạn, động lượng, biến động thấp, khối lượng...), biểu thức do dự án tự đặt. Không chép công thức nào từ *101 Formulaic Alphas*; bài đó chỉ được **dẫn link** để bạn đọc | bản quyền công thức thuộc WorldQuant; ý tưởng thì không thuộc ai |
| 2 | Biểu thức chạy được | Biểu thức viết bằng cú pháp giống Python và được một bộ đánh giá an toàn (duyệt AST, chỉ cho phép toán tử đã đăng ký) chạy trên dữ liệu giả. Toán tử do dự án tự định nghĩa; **cú pháp và ngữ nghĩa BRAIN có thể khác**, nên bạn tự đối chiếu | một nguồn sự thật duy nhất: biểu thức hiển thị chính là biểu thức đã chạy |
| 3 | "Dấu vân tay" của alpha | Chạy mỗi alpha trên hai bảng dữ liệu **giả** (một bảng ngẫu nhiên thuần, một bảng cài sẵn hiệu ứng đảo chiều) để đo turnover, Sharpe và tương quan giữa các alpha. Kết quả commit ở `quant/alphas/_fingerprints.json`, CI chạy lại và so (seed cố định) | cho thấy cả nhiễu (Sharpe ≈ 0 trên dữ liệu ngẫu nhiên) lẫn tín hiệu; không có số liệu thị trường thật nào để khẳng định |
| 4 | Ghi chú BRAIN | Mỗi alpha có ô "Ghi chú BRAIN của bạn", lưu trong localStorage (`alpha_notes`), nằm trong file export, **không lên repo** | nội dung BRAIN do chủ dự án nhập tay (ADR-0006) |
| 5 | Quy tắc 3 biến thể | Mỗi alpha liệt kê tối đa 3 biến thể gợi ý; lint từ chối nhiều hơn | khớp quy tắc nhật ký alpha |
| 6 | Giao diện học thuật | Áp dụng cho **toàn site** bằng token CSS và vài thành phần: phông chữ có chân (Source Serif 4, tự host, có bộ ký tự tiếng Việt), nền giấy, tiêu đề đánh số, khối "Tóm tắt", công thức đánh số, chú thích hình/bảng, danh mục "Tài liệu tham khảo". Không tải phông từ bên thứ ba | một diện mạo nhất quán, vẫn offline và không gửi request tới bên ngoài |

## Hệ quả

- Thư viện alpha **không phải** bản sao thư viện của WorldQuant và không khẳng định alpha nào "qua được BRAIN". Mọi alpha để `draft`.
- Sharpe trong thư viện chỉ là Sharpe trên dữ liệu giả để minh họa cơ chế, không phải kết quả đầu tư.
- Đổi giao diện không đổi dữ liệu hay URL; test e2e được cập nhật cho các chữ đổi (ví dụ "Đọc thêm" → "Tài liệu tham khảo").
