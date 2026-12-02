---
title: Tỉ lệ biến động ngắn trên dài
family: volatility
expression: -rank(stddev(returns, 5) / stddev(returns, 60))
horizon: ngắn (vài ngày)
data_category: Giá - khối lượng
status: draft
variants:
- expression: -rank(stddev(returns, 10) / stddev(returns, 60))
  note: Cửa sổ ngắn 10 ngày.
- expression: -rank(stddev(returns, 5) / stddev(returns, 120))
  note: Cửa sổ dài 120 ngày.
references: []
---

## Ý tưởng kinh tế

Giả thuyết: khi biến động 5 ngày gần đây vọt lên so với mức bình thường của chính mã (60 ngày), thường là do tin tức hoặc hoảng loạn nhất thời; biến động có xu hướng hồi về mức thường và giá cũng bớt bất ổn. Alpha bán các mã vừa tăng biến động đột ngột và mua các mã đang yên tĩnh hơn thường lệ.

Điểm đáng học: đây là tỉ lệ giữa hai ước lượng của cùng một đại lượng ở hai thang thời gian, một cách đo "bất thường so với chính mình".

## Giải nghĩa biểu thức

- `stddev(returns, 5)`: biến động ngắn hạn (5 ngày).
- `stddev(returns, 60)`: biến động nền (60 ngày).
- Tỉ số lớn hơn 1 nghĩa là gần đây biến động hơn thường lệ. `rank` rồi đảo dấu: bán mã bất ổn, mua mã yên tĩnh.

## Khi nào hỏng

- Ước lượng biến động trên 5 ngày chỉ có 5 điểm dữ liệu: rất nhiễu, dễ tạo turnover cao.
- Trước kỳ công bố kết quả kinh doanh, biến động tăng là *có chủ đích*; alpha không biết điều này.
- Không có cơ chế kinh tế rõ cho hướng giá; tín hiệu có thể chỉ là proxy của một nhân tố khác (ví dụ quy mô).
