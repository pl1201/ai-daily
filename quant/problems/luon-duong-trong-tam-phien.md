---
title: "Luôn dương trong tám bước"
topic: random-walk
difficulty: 4
target_minutes: 8
answer_value: 0.13671875
answer_expr: "35/256"
status: draft
---

## Đề

Một bước đi ngẫu nhiên đối xứng $S_k$ xuất phát từ 0, mỗi bước $\pm1$ với xác suất $\tfrac12$. Xác suất
$S_1>0,\ S_2>0,\dots,S_8>0$ (luôn dương trong 8 bước)?

## Gợi ý

Định lý bỏ phiếu hoặc lập luận phản xạ: xác suất luôn dương liên quan trực tiếp tới $P(S_{2n}=0)$.

## Lời giải

$P(S_1>0,\dots,S_{2n}>0)=\tfrac12P(S_{2n}=0)$. Với $n=4$: $\tfrac12\cdot\dfrac{\binom84}{2^8}=\tfrac12\cdot\tfrac{70}{256}=\tfrac{35}{256}\approx 0{,}137$.
