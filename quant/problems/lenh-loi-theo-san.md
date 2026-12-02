---
title: "Lệnh lỗi đến từ sàn nào"
topic: conditional-bayes
difficulty: 2
target_minutes: 4
answer_value: 0.4444444444444444
answer_expr: "4/9"
status: draft
---

## Đề

Lệnh được gửi tới sàn 1, 2, 3 với xác suất 50%, 30%, 20%. Xác suất lệnh bị lỗi ở từng sàn lần lượt là 2%, 5%, 10%.
Biết một lệnh vừa bị lỗi, xác suất nó đã đi qua sàn 3?

## Gợi ý

Tính xác suất đồng thời (đi sàn $i$ và lỗi) cho từng sàn rồi chuẩn hóa.

## Lời giải

Các số hạng: $0{,}5\cdot0{,}02=0{,}01$; $0{,}3\cdot0{,}05=0{,}015$; $0{,}2\cdot0{,}1=0{,}02$. Tổng $0{,}045$.
$P(\text{sàn 3}\mid\text{lỗi}) = 0{,}02/0{,}045 = 4/9\approx 0{,}444$. Sàn ít được dùng nhất lại gây gần nửa số lỗi.
