---
title: Động lượng 12-1 tháng
family: momentum
expression: rank(delay(close, 21) / delay(close, 252) - 1)
horizon: dài (vài tháng)
data_category: Giá - khối lượng
status: draft
variants:
- expression: rank(delay(close, 21) / delay(close, 126) - 1)
  note: Nhìn lại 6 tháng thay vì 12 tháng.
- expression: rank(delay(close, 21) / delay(close, 252) - 1) * rank(-stddev(returns, 60))
  note: Ưu tiên mã biến động thấp trong nhóm động lượng.
references:
- title: 'Jegadeesh, N. và Titman, S. (1993), "Returns to buying winners and selling losers: Implications for stock market efficiency", Journal of Finance 48(1), tr. 65-91'
  note: Nghiên cứu kinh điển về động lượng giá. Thuộc danh mục tham khảo của bài arXiv:1601.00991; tôi chưa tự đọc bài gốc, chỉ dẫn làm tài liệu đọc thêm về chủ đề chung (không phải nguồn của biểu thức này).
---

## Ý tưởng kinh tế

Giả thuyết: những mã tăng mạnh trong khoảng 3-12 tháng trước có xu hướng tiếp tục hơn mã kém, một hiện tượng được nghiên cứu từ lâu trong tài liệu học thuật (xem tài liệu tham khảo). Giải thích thường gặp: thông tin lan truyền chậm và nhà đầu tư phản ứng thiếu so với tin tốt.

Alpha này tính lợi nhuận từ 252 ngày trước đến 21 ngày trước, **bỏ qua tháng gần nhất** vì hiệu ứng đảo chiều ngắn hạn có thể làm nhiễu tín hiệu. Đây là cách phổ biến trong thực hành, không phải điều bắt buộc.

## Giải nghĩa biểu thức

- `delay(close, 21)`: giá cách đây khoảng một tháng giao dịch (21 ngày).
- `delay(close, 252)`: giá cách đây khoảng một năm giao dịch (252 ngày).
- Tỉ số trừ 1: lợi nhuận từ 12 tháng trước đến 1 tháng trước (bỏ tháng gần nhất).
- `rank(...)`: điểm cao cho mã tăng nhiều. Không có dấu `-`: mua người thắng, bán người thua.

## Khi nào hỏng

- "Động lượng sụp đổ": khi thị trường đảo chiều mạnh sau khủng hoảng, người thua phục hồi nhanh nhất và alpha lỗ nặng.
- Cần cửa sổ dài (252 ngày): các ngày đầu của dữ liệu chưa có tín hiệu, và mã mới niêm yết không có tín hiệu.
- Turnover thấp là ưu điểm, nhưng cũng nghĩa là ít điểm dữ liệu độc lập: Sharpe đo được rất nhiễu.
