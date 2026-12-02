---
title: "Hai trạng thái sau ba bước"
topic: markov-chain
difficulty: 2
target_minutes: 5
answer_value: 0.65
answer_expr: "13/20"
status: draft
---

## Đề

Chuỗi Markov hai trạng thái 1 và 2: từ 1 sang 2 với xác suất $0{,}2$, từ 2 sang 1 với xác suất $0{,}3$. Xuất phát từ 1,
xác suất đang ở trạng thái 1 sau đúng 3 bước?

## Gợi ý

Tính phân phối sau từng bước, hoặc dùng công thức $P_t(1\to1)=\tfrac{b}{a+b}+\tfrac{a}{a+b}\lambda^t$ với $\lambda=1-a-b$.

## Lời giải

Bước 1: $(0{,}8;\ 0{,}2)$. Bước 2: trạng thái 1 có $0{,}8\cdot0{,}8+0{,}2\cdot0{,}3=0{,}70$. Bước 3: $0{,}70\cdot0{,}8+0{,}30\cdot0{,}3=0{,}65$.
Công thức: $0{,}6+0{,}4\cdot0{,}5^3=0{,}65$.
