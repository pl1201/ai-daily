---
title: Phần bù kém thanh khoản
family: liquidity
expression: rank(ts_mean(abs(returns) / (volume * close), 20))
horizon: dài (vài tháng)
data_category: Giá - khối lượng
status: draft
variants:
- expression: rank(ts_mean(abs(returns) / (volume * close), 60))
  note: 'Cửa sổ 60 ngày: ổn định hơn.'
- expression: rank(log(ts_mean(abs(returns) / (volume * close), 20)))
  note: Lấy logarit để bớt lệch phân phối.
references:
- title: Pastor, L. và Stambaugh, R.F. (2003), "Liquidity Risk and Expected Stock Returns", Journal of Political Economy 111(3), tr. 642-685
  note: Liên quan về thanh khoản và lợi suất kỳ vọng. Thuộc danh mục tham khảo của bài arXiv:1601.00991; tôi chưa tự đọc bài gốc, chỉ dẫn làm tài liệu đọc thêm về chủ đề chung (không phải nguồn của biểu thức này).
---

## Ý tưởng kinh tế

Giả thuyết: mã kém thanh khoản (giá dao động nhiều với mỗi đơn vị tiền giao dịch) phải đưa ra mức sinh lợi kỳ vọng cao hơn để bù cho rủi ro và chi phí khi muốn thoát vị thế. Alpha mua mã kém thanh khoản, bán mã dễ giao dịch.

Thước đo ở đây là tỉ lệ giữa biên độ giá và giá trị giao dịch: lợi nhuận tuyệt đối chia cho giá trị giao dịch trong ngày (khối lượng nhân giá). Giá trị lớn nghĩa là một lượng tiền nhỏ đã làm giá dịch chuyển nhiều.

## Giải nghĩa biểu thức

- `abs(returns)`: độ lớn của lợi nhuận ngày, bất kể hướng.
- `volume * close`: giá trị giao dịch trong ngày (xấp xỉ bằng tiền).
- Tỉ số: dịch chuyển giá trên mỗi đơn vị tiền giao dịch; `ts_mean(..., 20)` lấy trung bình 20 ngày để bớt nhiễu.
- `rank(...)`: điểm cao cho mã kém thanh khoản nhất.

## Khi nào hỏng

- Mã kém thanh khoản khó và đắt để giao dịch: lợi thế trên giấy có thể biến mất khi tính trượt giá và giới hạn quy mô.
- Trong khủng hoảng thanh khoản, mã này bị bán tháo mạnh nhất.
- Alpha có thể chỉ là proxy cho yếu tố quy mô nhỏ; cần kiểm tương quan với các alpha khác.
