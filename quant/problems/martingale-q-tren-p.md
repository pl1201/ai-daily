---
title: "Chạm +4 trước -4 khi có xu hướng"
topic: martingale
difficulty: 4
target_minutes: 8
answer_value: 0.8350515463917526
answer_expr: "81/97"
status: draft
---

## Đề

Bước đi $\pm1$ với xác suất lên $0{,}6$, xuống $0{,}4$, xuất phát từ 0. Xác suất chạm $+4$ trước khi chạm $-4$?

## Gợi ý

Với $r=q/p$, quá trình $r^{S_n}$ là martingale.

## Lời giải

$E[r^{S_T}]=r^0=1$ với $r=\tfrac23$. Gọi $P$ là xác suất chạm $+4$: $P\,r^4+(1-P)\,r^{-4}=1$, suy ra
$P=\dfrac{1-r^{-4}}{r^4-r^{-4}}=\dfrac{1}{1+r^4}=\dfrac{81}{97}\approx 0{,}835$.
