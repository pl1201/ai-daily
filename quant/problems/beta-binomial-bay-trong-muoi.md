---
title: "Bảy thắng trong mười lệnh"
topic: statistics
difficulty: 4
target_minutes: 7
answer_value: 0.6666666666666666
answer_expr: "2/3"
status: draft
---

## Đề

Xác suất thắng $\theta$ của một chiến lược chưa biết, tiên nghiệm đều trên $[0,1]$. Bạn quan sát 7 lệnh thắng trong 10
lệnh. Xác suất lệnh *tiếp theo* thắng (theo hậu nghiệm)?

## Gợi ý

Hậu nghiệm là Beta$(1+7,\ 1+3)$. Xác suất lệnh tiếp theo thắng là trung bình hậu nghiệm.

## Lời giải

Hậu nghiệm Beta$(8,4)$ có trung bình $\tfrac{8}{12}=\tfrac23$. (Quy tắc kế tiếp Laplace: $\tfrac{k+1}{n+2}$.)
