---
title: Biến động thấp
family: volatility
expression: -rank(stddev(returns, 60))
horizon: dài (vài tháng)
data_category: Giá - khối lượng
status: draft
variants:
- expression: -rank(stddev(returns, 120))
  note: 'Cửa sổ 120 ngày: ổn định hơn.'
- expression: -rank(stddev(returns, 20))
  note: 'Cửa sổ 20 ngày: nhanh hơn, nhiễu hơn.'
references:
- title: Grinold, R.C. và Kahn, R.N. (2000), "Active Portfolio Management", McGraw-Hill
  note: Sách giáo trình về quản lý chủ động (IC, breadth). Chưa tự đọc; dẫn làm tài liệu đọc thêm.
---

## Ý tưởng kinh tế

Giả thuyết: nhà đầu tư thích các mã "nổi tiếng" biến động mạnh (hy vọng trúng lớn) nên trả giá cao cho chúng, khiến mã biến động thấp bị định giá thấp tương đối. Alpha mua mã biến động thấp, bán mã biến động cao. Đây là giả thuyết thường được nhắc đến; bài này chưa dẫn nguồn đã kiểm.

Về cấu trúc, đây là alpha dùng *rủi ro* làm tín hiệu chứ không phải giá: biến động ổn định theo thời gian, nên tín hiệu thay đổi rất chậm và turnover thấp.

## Giải nghĩa biểu thức

- `stddev(returns, 60)`: độ lệch chuẩn của lợi nhuận ngày trong 60 ngày gần nhất.
- `rank(...)`: xếp hạng từ biến động thấp nhất (0) đến cao nhất (1).
- Dấu `-`: điểm cao cho mã biến động thấp (mua), điểm thấp cho mã biến động cao (bán).

## Khi nào hỏng

- Giai đoạn thị trường tăng mạnh kiểu đầu cơ: mã biến động cao thắng áp đảo.
- Danh mục thiên về ngành ổn định (tiện ích, tiêu dùng thiết yếu): bạn vô tình đặt cược vào ngành, nên cần trung hòa ngành.
- Biến động ổn định nên Sharpe đo được ít điểm dữ liệu độc lập và rất nhiễu.
