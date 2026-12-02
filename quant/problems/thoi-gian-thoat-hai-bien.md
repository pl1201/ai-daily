---
title: "Thời gian thoát khỏi khoảng (-4, 6)"
topic: martingale
difficulty: 4
target_minutes: 8
answer_value: 24.0
answer_expr: "24"
status: draft
---

## Đề

Bước đi ngẫu nhiên đối xứng $\pm1$ xuất phát từ 0, dừng lần đầu khi chạm $-4$ hoặc $+6$. Kỳ vọng số bước?

## Gợi ý

Tìm một đại lượng dạng $S_n^2 - n$ là martingale rồi dùng định lý dừng.

## Lời giải

$S_n^2-n$ là martingale. $E[S_T^2]=E[T]$. $S_T=-4$ với xác suất $\tfrac{6}{10}$ và $+6$ với xác suất $\tfrac{4}{10}$,
nên $E[S_T^2]=16\cdot0{,}6+36\cdot0{,}4=24$. Tổng quát: $E[T]=a\cdot b=4\cdot6$.
