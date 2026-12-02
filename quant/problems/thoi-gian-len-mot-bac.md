---
title: "Thời gian lên một bậc"
topic: random-walk
difficulty: 3
target_minutes: 6
answer_value: 5.0
answer_expr: "5"
status: draft
---

## Đề

Chuỗi bước độc lập, mỗi bước $+1$ với xác suất $0{,}6$, $-1$ với xác suất $0{,}4$, xuất phát từ 0. Kỳ vọng số bước
cho tới lần đầu chạm $+1$?

## Gợi ý

Dùng đồng nhất thức Wald: $S_n-n(p-q)$ là martingale.

## Lời giải

Với $T$ là thời điểm chạm $+1$, $E[S_T]=1=(p-q)E[T]$ nên $E[T]=\dfrac1{0{,}2}=5$.
