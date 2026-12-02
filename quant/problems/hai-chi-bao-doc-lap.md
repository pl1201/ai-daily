---
title: "Hai chỉ báo cùng bật"
topic: conditional-bayes
difficulty: 2
target_minutes: 5
answer_value: 0.5764705882352941
answer_expr: "49/85"
status: draft
---

## Đề

Một sự kiện rủi ro xảy ra với xác suất 10% mỗi tuần. Hai chỉ báo độc lập với nhau (khi biết sự kiện có xảy ra hay
không): mỗi chỉ báo bật với xác suất 70% khi sự kiện xảy ra và 20% khi không. Tuần này cả hai cùng bật. Xác suất
sự kiện xảy ra?

## Gợi ý

Độc lập có điều kiện nghĩa là nhân xác suất của hai chỉ báo *trong từng trường hợp*, không nhân chúng ở mức không điều kiện.

## Lời giải

$P(A\mid\text{cả hai}) = \dfrac{0{,}1\cdot 0{,}7^2}{0{,}1\cdot 0{,}7^2 + 0{,}9\cdot 0{,}2^2} = \dfrac{0{,}049}{0{,}085} = \dfrac{49}{85}\approx 0{,}576$.
