---
title: "Về gốc trên lưới 2 chiều sau 4 bước"
topic: random-walk
difficulty: 4
target_minutes: 8
answer_value: 0.140625
answer_expr: "9/64"
status: draft
---

## Đề

Một hạt ở gốc của lưới nguyên 2 chiều, mỗi bước đi ngẫu nhiên đều tới một trong 4 ô kề (lên, xuống, trái, phải).
Xác suất nó ở đúng gốc sau 4 bước?

## Gợi ý

Xoay hệ trục 45 độ: tọa độ $u=x+y$, $v=x-y$ là hai bước đi $\pm1$ độc lập.

## Lời giải

Sau phép xoay, mỗi bước thay đổi cả $u$ và $v$ bởi $\pm1$ độc lập. Về gốc cần $u=v=0$ sau 4 bước:
$\left(\binom42/2^4\right)^2=(\tfrac{6}{16})^2=\tfrac9{64}\approx 0{,}141$.
