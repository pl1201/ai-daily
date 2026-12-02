---
title: Khe hở qua đêm
family: gap-intraday
expression: -rank(open / delay(close, 1) - 1)
horizon: ngắn (vài ngày)
data_category: Giá - khối lượng
status: draft
variants:
- expression: -rank(open / delay(close, 1) - 1) * rank(volume / ts_mean(volume, 20))
  note: Chỉ nhấn mạnh khe hở khi khối lượng cao.
- expression: -rank(ts_sum(open / delay(close, 1) - 1, 3))
  note: Cộng dồn khe hở 3 ngày.
references: []
---

## Ý tưởng kinh tế

Khe hở qua đêm là chênh lệch giữa giá mở cửa hôm nay và giá đóng cửa hôm qua. Giả thuyết: một phần khe hở là phản ứng thái quá với tin ngoài giờ hoặc dòng lệnh mở cửa mất cân bằng, nên có thể giảm bớt sau đó. Alpha bán mã mở cửa cao hơn hôm qua và mua mã mở cửa thấp hơn.

Lưu ý thực hành: alpha này dùng giá mở cửa của *hôm nay*, nên ở dạng thật nó thường là alpha "độ trễ 0" (giao dịch quanh giờ mở cửa). Bảng dấu vân tay của dự án chấm tất cả alpha theo độ trễ 1 ngày (tín hiệu cuối ngày t-1 ăn lợi nhuận ngày t) để so sánh công bằng, nên con số của alpha này không phản ánh cách giao dịch đúng của nó.

## Giải nghĩa biểu thức

- `delay(close, 1)`: giá đóng cửa hôm qua.
- `open / delay(close, 1) - 1`: tỉ lệ khe hở qua đêm (dương: mở cửa cao hơn hôm qua).
- `rank` rồi dấu `-`: điểm cao cho mã mở cửa thấp nhất (mua), điểm thấp cho mã mở cửa cao nhất (bán).

## Khi nào hỏng

- Khe hở do tin thật (kết quả kinh doanh, sáp nhập) thường không đảo chiều.
- Giá mở cửa là giá khó khớp nhất trong ngày; chi phí trượt giá thực tế có thể lớn hơn mô phỏng.
- Phải xử lý chia tách, cổ tức: giá đóng cửa hôm qua cần điều chỉnh nếu hôm nay là ngày giao dịch không hưởng quyền.
