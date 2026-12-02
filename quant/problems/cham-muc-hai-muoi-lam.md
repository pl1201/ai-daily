---
title: "Chạm mốc 25 trước khi về 0"
topic: martingale
difficulty: 2
target_minutes: 5
answer_value: 0.4
answer_expr: "2/5"
status: draft
---

## Đề

Vốn của bạn là 10 đơn vị. Mỗi ván bạn thắng hoặc thua đúng 1 đơn vị với xác suất bằng nhau và độc lập. Bạn chơi
cho tới khi vốn bằng 25 hoặc bằng 0. Xác suất kết thúc ở 25?

## Gợi ý

Với ván công bằng, vốn là một martingale. Áp dụng định lý dừng tùy chọn tại thời điểm chạm biên.

## Lời giải

$E[X_T]=X_0=10$. $X_T\in\{0,25\}$ nên $25\cdot P(\text{25})=10$, $P=\tfrac{10}{25}=\tfrac25$.
