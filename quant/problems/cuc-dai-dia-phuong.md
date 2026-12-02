---
title: "Đỉnh cục bộ trong chuỗi giá"
topic: indicator-expectation
difficulty: 3
target_minutes: 5
answer_value: 7.666666666666667
answer_expr: "23/3"
status: draft
---

## Đề

25 mức giá đóng cửa liên tiếp là các biến liên tục độc lập, cùng phân phối. Một phiên (không phải phiên đầu hay
cuối) là *đỉnh cục bộ* nếu giá cao hơn cả hai phiên kề. Kỳ vọng số đỉnh cục bộ?

## Gợi ý

Trong ba giá liên tiếp, giá nào là lớn nhất cũng có xác suất như nhau.

## Lời giải

Với phiên $i$ ở giữa, $P(\text{giá}_i\text{ lớn nhất trong 3}) = 1/3$. Có 23 phiên ở giữa, $E=23/3\approx 7{,}67$.
