---
title: "Giá nhân đôi hoặc giảm một nửa"
topic: martingale
difficulty: 4
target_minutes: 7
answer_value: 0.2
answer_expr: "1/5"
status: draft
---

## Đề

Một tài sản giá 100. Mỗi kỳ giá *nhân đôi* với xác suất $\tfrac13$ hoặc *giảm một nửa* với xác suất $\tfrac23$, độc
lập giữa các kỳ. Xác suất giá chạm 400 trước khi chạm 25?

## Gợi ý

Kiểm tra $E[\text{hệ số}]=1$: giá là một martingale. Áp dụng định lý dừng thay vì giải hệ truy hồi.

## Lời giải

$E[S_T]=100$ nên $400P+25(1-P)=100$, $P=\dfrac{75}{375}=\dfrac15$. (Kiểm tra martingale:
$\tfrac13\cdot2+\tfrac23\cdot\tfrac12=1$.)
