---
title: "Trung bình của những tín hiệu vượt ngưỡng"
topic: statistics
difficulty: 3
target_minutes: 6
answer_value: 1.52513527616098
answer_expr: "phi(1)/(1-Phi(1))"
status: draft
---

## Đề

Một thống kê $Z\sim N(0,1)$. Bạn chỉ giữ những lần $Z>1$ ("tín hiệu vượt ngưỡng"). Trung bình của $Z$ trong các lần được giữ?

## Gợi ý

Kỳ vọng của chuẩn tắc bị cắt: $E[Z\mid Z>a]=\varphi(a)/(1-\Phi(a))$ (tỉ số Mills ngược).

## Lời giải

$E[Z\mid Z>1]=\dfrac{\varphi(1)}{1-\Phi(1)}=\dfrac{0{,}2420}{0{,}1587}\approx 1.5251$. Chỉ chọn lọc những kết quả vượt ngưỡng
đã làm trung bình phình ra ($>1$); đó là thiên lệch chọn lọc trong backtest.
