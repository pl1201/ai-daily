---
title: "Chọn quỹ sau hai quý thắng"
topic: conditional-bayes
difficulty: 2
target_minutes: 5
answer_value: 0.4675324675324675
answer_expr: "36/77"
status: draft
---

## Đề

Ba quỹ A, B, C thắng thị trường trong mỗi quý với xác suất lần lượt 60%, 50%, 40%, các quý độc lập. Bạn chọn ngẫu
nhiên một quỹ (mỗi quỹ xác suất 1/3) mà không biết là quỹ nào, rồi quan sát nó thắng cả hai quý liên tiếp. Xác
suất bạn đã chọn quỹ A?

## Gợi ý

Khả năng quan sát được hai quý thắng với quỹ có xác suất $p$ là $p^2$.

## Lời giải

Trọng số: $0{,}36,\ 0{,}25,\ 0{,}16$ (tổng $0{,}77$). Vậy $P(A\mid\text{2 thắng}) = \dfrac{0{,}36}{0{,}77} = \dfrac{36}{77}\approx 0{,}468$.
