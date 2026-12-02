---
title: "Năm điểm trong nửa đoạn"
topic: order-statistics
difficulty: 4
target_minutes: 8
answer_value: 0.1875
answer_expr: "3/16"
status: draft
---

## Đề

Năm điểm được chọn độc lập, đều trên đoạn $[0,1]$. Xác suất cả năm điểm nằm gọn trong *một* đoạn con có độ dài
$\tfrac12$ (tức là $\max-\min\le\tfrac12$)?

## Gợi ý

Cố định điểm nhỏ nhất. Các điểm còn lại phải rơi vào đoạn dài $\tfrac12$ kể từ nó; điều kiện hóa theo vị trí điểm nhỏ nhất, hoặc dùng công thức phân phối của độ rộng mẫu.

## Lời giải

Phân phối của độ rộng $R=\max-\min$ của $n$ điểm đều: $P(R\le a)=n a^{n-1}-(n-1)a^n$ với $0\le a\le1$.
Với $n=5$, $a=\tfrac12$: $5\cdot\tfrac1{16}-4\cdot\tfrac1{32}=\tfrac{5}{16}-\tfrac{2}{16}=\tfrac3{16}$.
