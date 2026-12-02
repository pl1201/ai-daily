---
title: Đảo chiều 5 ngày
family: reversal
expression: -rank(delta(close, 5) / delay(close, 5))
horizon: ngắn (vài ngày)
data_category: Giá - khối lượng
status: draft
variants:
- expression: -rank(delta(close, 3) / delay(close, 3))
  note: 'Cửa sổ ngắn hơn (3 ngày): phản ứng nhanh hơn, turnover cao hơn.'
- expression: -rank(delta(close, 10) / delay(close, 10))
  note: 'Cửa sổ dài hơn (10 ngày): bớt nhiễu, turnover thấp hơn.'
- expression: -rank(delta(close, 5) / (delay(close, 5) * stddev(returns, 20)))
  note: 'Chia cho biến động: coi mức tăng/giảm lớn so với biến động thường ngày của chính mã.'
references:
- title: Avellaneda, M. và Lee, J.H. (2010), "Statistical arbitrage in the U.S. equity market", Quantitative Finance 10(7), tr. 761-782
  note: Liên quan về chủ đề hồi quy về trung bình. Thuộc danh mục tham khảo của bài arXiv:1601.00991; tôi chưa tự đọc bài gốc, chỉ dẫn làm tài liệu đọc thêm về chủ đề chung (không phải nguồn của biểu thức này).
---

## Ý tưởng kinh tế

Giả thuyết: giá vừa tăng mạnh trong vài ngày có xu hướng giảm bớt, giá vừa giảm mạnh có xu hướng hồi lại. Một cách giải thích là nhà đầu tư cần thanh khoản: người bán gấp phải chấp nhận giá thấp, người cung cấp thanh khoản được trả công khi giá hồi. Một cách khác là phản ứng thái quá với tin tức rồi điều chỉnh.

Alpha mua các mã giảm nhiều nhất và bán các mã tăng nhiều nhất trong 5 ngày qua. Đây là giả thuyết, không phải điều bảo đảm: trên thị trường thật hiệu ứng này có thể yếu, đổi dấu theo giai đoạn và bị chi phí giao dịch ăn mất (turnover cao).

## Giải nghĩa biểu thức

- `delta(close, 5) / delay(close, 5)`: lợi nhuận 5 ngày của mỗi mã (giá hôm nay trừ giá 5 ngày trước, chia giá 5 ngày trước).
- `rank(...)`: xếp hạng các mã trong ngày từ 0 (giảm nhiều nhất) đến 1 (tăng nhiều nhất). Chỉ giữ thứ tự nên một mã tăng đột biến không áp đảo tín hiệu.
- Dấu `-` đảo chiều: điểm cao cho mã giảm nhiều (mua), điểm thấp cho mã tăng nhiều (bán).

## Khi nào hỏng

- Thị trường có xu hướng mạnh (động lượng thắng đảo chiều): alpha đi ngược xu hướng và lỗ liên tục.
- Mã tăng vì tin tức thật (kết quả kinh doanh): giá không quay đầu mà tiếp tục đi.
- Chi phí giao dịch: turnover của alpha này cao hơn nhiều so với các alpha động lượng và biến động trong thư viện; lợi thế gộp có thể biến mất sau chi phí.
