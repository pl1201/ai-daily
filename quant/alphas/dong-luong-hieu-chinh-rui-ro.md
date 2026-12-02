---
title: Động lượng hiệu chỉnh rủi ro
family: momentum
expression: rank(ts_mean(returns, 60) / stddev(returns, 60))
horizon: trung (vài tuần)
data_category: Giá - khối lượng
status: draft
variants:
- expression: rank(ts_mean(returns, 120) / stddev(returns, 120))
  note: Cửa sổ dài hơn (120 ngày).
- expression: rank(ts_mean(returns, 30) / stddev(returns, 30))
  note: Cửa sổ ngắn hơn (30 ngày), phản ứng nhanh hơn.
references:
- title: 'Jegadeesh, N. và Titman, S. (1993), "Returns to buying winners and selling losers: Implications for stock market efficiency", Journal of Finance 48(1), tr. 65-91'
  note: Nghiên cứu kinh điển về động lượng giá. Thuộc danh mục tham khảo của bài arXiv:1601.00991; tôi chưa tự đọc bài gốc, chỉ dẫn làm tài liệu đọc thêm về chủ đề chung (không phải nguồn của biểu thức này).
- title: Grinold, R.C. và Kahn, R.N. (2000), "Active Portfolio Management", McGraw-Hill
  note: Sách giáo trình về quản lý chủ động (IC, breadth). Chưa tự đọc; dẫn làm tài liệu đọc thêm.
---

## Ý tưởng kinh tế

Động lượng thuần túy ưu ái những mã tăng nhiều, nhưng mã biến động mạnh dễ có mức tăng lớn chỉ vì dao động. Chia lợi nhuận trung bình cho độ biến động cho ra một "Sharpe cục bộ" của từng mã trong 60 ngày: mã tăng đều và ổn định điểm cao hơn mã tăng nhờ vài cú nhảy.

Ý tưởng chung: chuẩn hóa tín hiệu theo rủi ro để các mã được so sánh công bằng.

## Giải nghĩa biểu thức

- `ts_mean(returns, 60)`: lợi nhuận ngày trung bình trong 60 ngày gần nhất của mã.
- `stddev(returns, 60)`: độ biến động của lợi nhuận ngày trong cùng cửa sổ.
- Tỉ số: lợi nhuận trên mỗi đơn vị rủi ro; `rank` đổi thành thứ tự cắt ngang.

## Khi nào hỏng

- Mã biến động rất thấp (gần như đứng yên) có tỉ số lớn bất thường vì mẫu số nhỏ.
- Ước lượng biến động trên 60 ngày bản thân đã nhiễu; tỉ số hai đại lượng nhiễu càng nhiễu hơn.
- Như mọi alpha động lượng, chịu rủi ro đảo chiều thị trường đột ngột.
