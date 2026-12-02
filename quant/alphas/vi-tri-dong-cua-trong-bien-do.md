---
title: Vị trí đóng cửa trong biên độ ngày
family: gap-intraday
expression: -rank((close - low) / (high - low + 0.0001))
horizon: ngắn (vài ngày)
data_category: Giá - khối lượng
status: draft
variants:
- expression: -rank(ts_mean((close - low) / (high - low + 0.0001), 3))
  note: Trung bình 3 ngày để giảm nhiễu.
- expression: -rank((close - low) / (high - low + 0.0001)) * rank(volume / ts_mean(volume, 20))
  note: Nhấn mạnh ngày có khối lượng lớn.
references: []
---

## Ý tưởng kinh tế

Đóng cửa gần đáy của biên độ ngày (giá thấp nhất) nghĩa là bên bán áp đảo vào cuối phiên; gần đỉnh thì bên mua áp đảo. Giả thuyết đảo chiều: áp lực cuối phiên cực đoan có thể đã đẩy giá đi quá xa, và ngày hôm sau giá hồi một phần. Alpha mua mã đóng cửa gần đáy và bán mã đóng cửa gần đỉnh.

"Vị trí đóng cửa trong biên độ" là một chỉ báo kỹ thuật quen thuộc, nên bạn có thể gặp nhiều biến thể tương tự.

## Giải nghĩa biểu thức

- `close - low`: giá đóng cửa cao hơn giá thấp nhất của ngày bao nhiêu.
- `high - low + 0.0001`: biên độ ngày; cộng 0,0001 để tránh chia cho 0 khi giá không đổi.
- Tỉ số nằm trong [0, 1]: 0 = đóng ở đáy, 1 = đóng ở đỉnh. `rank` rồi dấu `-`: mua mã đóng gần đáy.

## Khi nào hỏng

- Ngày biên độ rất hẹp cho tỉ số bất ổn (chia hai số nhỏ).
- Ngày có tin lớn: đóng cửa ở cực trị là thông tin chứ không phải áp lực nhất thời.
- Chỉ dùng thông tin một ngày nên turnover cao và nhiễu.
