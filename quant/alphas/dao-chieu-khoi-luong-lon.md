---
title: Đảo chiều khi khối lượng bất thường
family: volume
expression: -rank(returns) * rank(volume / ts_mean(volume, 20))
horizon: ngắn (vài ngày)
data_category: Giá - khối lượng
status: draft
variants:
- expression: -rank(returns) * rank(volume / ts_mean(volume, 60))
  note: So khối lượng với mức nền 60 ngày.
- expression: -rank(ts_sum(returns, 3)) * rank(volume / ts_mean(volume, 20))
  note: Lợi nhuận 3 ngày thay vì 1 ngày.
references:
- title: Pastor, L. và Stambaugh, R.F. (2003), "Liquidity Risk and Expected Stock Returns", Journal of Political Economy 111(3), tr. 642-685
  note: Liên quan về thanh khoản và lợi suất kỳ vọng. Thuộc danh mục tham khảo của bài arXiv:1601.00991; tôi chưa tự đọc bài gốc, chỉ dẫn làm tài liệu đọc thêm về chủ đề chung (không phải nguồn của biểu thức này).
---

## Ý tưởng kinh tế

Giả thuyết: một cú giá lớn đi kèm khối lượng bất thường thường do dòng lệnh lớn cần thanh khoản (một người mua hoặc bán gấp), nên giá bị đẩy lệch tạm thời và hồi lại sau đó. Cú giá không kèm khối lượng thường mang nhiều thông tin hơn và ít đảo chiều. Vì vậy alpha chỉ đảo chiều mạnh khi khối lượng cao.

Alpha kết hợp hai nguồn dữ liệu (giá và khối lượng) bằng phép nhân hai thứ hạng: tín hiệu chỉ lớn khi cả hai cùng cực đoan.

## Giải nghĩa biểu thức

- `-rank(returns)`: đảo chiều theo lợi nhuận hôm nay (mua mã giảm, bán mã tăng).
- `volume / ts_mean(volume, 20)`: khối lượng hôm nay so với mức trung bình 20 ngày của chính mã (lớn hơn 1: bất thường).
- `rank(...)` của tỉ lệ này làm trọng số: khối lượng càng bất thường thì đảo chiều càng được tin.
- Phép nhân: tín hiệu lớn khi mã giảm mạnh *và* khối lượng cao (mua), hoặc tăng mạnh *và* khối lượng cao (bán).

## Khi nào hỏng

- Khối lượng cao do tin thật (kết quả kinh doanh): giá tiếp tục chứ không đảo chiều.
- Tích hai thứ hạng có phân phối lệch, dễ tập trung tín hiệu vào ít mã.
- Khối lượng giao dịch bị ảnh hưởng bởi các sự kiện định kỳ (đáo hạn phái sinh, cơ cấu chỉ số) không liên quan tới giá.
