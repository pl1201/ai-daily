---
title: Gần đỉnh 52 tuần
family: momentum
expression: rank(close / ts_max(close, 252))
horizon: trung (vài tuần)
data_category: Giá - khối lượng
status: draft
variants:
- expression: rank(close / ts_max(close, 126))
  note: Đỉnh 6 tháng thay vì 52 tuần.
- expression: rank(close / ts_max(close, 252)) * rank(-stddev(returns, 20))
  note: Kết hợp với biến động ngắn hạn thấp.
references: []
---

## Ý tưởng kinh tế

Giả thuyết: nhà đầu tư neo vào các mốc giá nổi bật như đỉnh 52 tuần. Khi giá tiến sát đỉnh, họ ngại mua thêm, nên tin tốt chưa được phản ánh hết; khi giá cách xa đỉnh, họ ngại bán lỗ. Do đó mã gần đỉnh có thể tiếp tục tăng. Đây là một ý tưởng được nhiều người biết đến; bài này chưa dẫn nguồn đã kiểm.

Alpha dùng tỉ lệ giá hiện tại trên đỉnh 252 ngày: bằng 1 khi đang ở đỉnh, nhỏ hơn khi cách xa.

## Giải nghĩa biểu thức

- `ts_max(close, 252)`: giá đóng cửa cao nhất trong 252 ngày gần nhất của mã.
- `close / ts_max(...)`: độ gần đỉnh, nằm trong (0, 1].
- `rank(...)`: xếp hạng cắt ngang; mã sát đỉnh nhất điểm cao nhất.

## Khi nào hỏng

- Thị trường giảm sâu: mọi mã đều cách xa đỉnh, tín hiệu chỉ còn phản ánh mức giảm tương đối.
- Mã có đỉnh cũ do sự kiện bất thường (sáp nhập, chia tách chưa điều chỉnh giá) cho tín hiệu sai.
- Tương quan cao với động lượng 12-1: thêm cả hai vào danh mục có thể không đa dạng hóa như tưởng (xem bảng tương quan).
