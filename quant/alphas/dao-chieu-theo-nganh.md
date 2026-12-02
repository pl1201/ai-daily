---
title: Đảo chiều trung hòa theo ngành
family: reversal
expression: industry_neutralize(-rank(delta(close, 5) / delay(close, 5)))
horizon: ngắn (vài ngày)
data_category: Giá - khối lượng
status: draft
variants:
- expression: industry_neutralize(-rank(delta(close, 10) / delay(close, 10)))
  note: Cửa sổ 10 ngày thay vì 5.
- expression: industry_neutralize(decay_linear(-rank(delta(close, 5) / delay(close, 5)), 5))
  note: Thêm decay để giảm turnover.
references:
- title: Avellaneda, M. và Lee, J.H. (2010), "Statistical arbitrage in the U.S. equity market", Quantitative Finance 10(7), tr. 761-782
  note: Liên quan về chủ đề hồi quy về trung bình. Thuộc danh mục tham khảo của bài arXiv:1601.00991; tôi chưa tự đọc bài gốc, chỉ dẫn làm tài liệu đọc thêm về chủ đề chung (không phải nguồn của biểu thức này).
- title: Grinold, R.C. và Kahn, R.N. (2000), "Active Portfolio Management", McGraw-Hill
  note: Sách giáo trình về quản lý chủ động (IC, breadth). Chưa tự đọc; dẫn làm tài liệu đọc thêm.
---

## Ý tưởng kinh tế

Khi cả ngành tăng hoặc giảm, alpha đảo chiều thuần túy sẽ cùng lúc mua hoặc bán cả một ngành: bạn vô tình đặt cược vào ngành thay vì vào từng mã. Trung hòa theo ngành loại phơi nhiễm đó: mỗi mã chỉ được so với các mã cùng ngành, nên alpha đo phần giá lệch *so với ngành của nó*.

Ý chung của trung hòa: bạn muốn tín hiệu là phần *đặc thù* của mã, không phải phần chung với nhóm (thị trường, ngành). Trong dữ liệu giả của dự án, "ngành" là nhóm mã gán sẵn để minh họa kỹ thuật.

## Giải nghĩa biểu thức

- `-rank(delta(close, 5) / delay(close, 5))`: tín hiệu đảo chiều như alpha cơ bản.
- `industry_neutralize(x)`: với mỗi ngày và mỗi ngành, trừ đi trung bình của ngành đó. Tổng tín hiệu trong từng ngành bằng 0.
- Hệ quả: danh mục gần như không nghiêng về ngành nào (trung lập ngành).

## Khi nào hỏng

- Phân loại ngành sai hoặc ngành quá nhỏ làm tín hiệu còn lại chủ yếu là nhiễu.
- Khi dữ liệu thật có nhiều ngành rất ít mã, trừ trung bình ngành có thể làm mất gần hết tín hiệu.
- Trung hòa không loại được các phơi nhiễm khác (quy mô, giá trị, động lượng...).
- Trong dữ liệu giả của dự án, "ngành" là nhóm gán sẵn không có cấu trúc chung thật nên bản trung hòa gần như trùng alpha gốc (xem tương quan trong bảng dấu vân tay). Trên dữ liệu thật, khác biệt lớn hơn nhiều.
