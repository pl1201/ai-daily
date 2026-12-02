---
title: "Chạm mốc +3 trong 6 bước"
topic: random-walk
difficulty: 4
target_minutes: 8
answer_value: 0.21875
answer_expr: "7/32"
status: draft
---

## Đề

Bước đi ngẫu nhiên đối xứng $S_k$ xuất phát từ 0 với các bước $\pm1$. Xác suất giá trị lớn nhất của $S_0,\dots,S_6$
đạt ít nhất 3?

## Gợi ý

Nguyên lý phản xạ: $P(\max_{k\le n}S_k\ge a)=P(S_n\ge a)+P(S_n>a)$.

## Lời giải

$S_6\in\{-6,\dots,6\}$ chẵn. $P(S_6\ge3)=P(S_6=4)+P(S_6=6)=\tfrac{6+1}{64}=\tfrac7{64}$ và $P(S_6>3)$ cũng bằng $\tfrac7{64}$.
Tổng $=\tfrac{14}{64}=\tfrac7{32}\approx 0{,}219$.
