---
title: "Số lần về gốc trong 20 bước"
topic: random-walk
difficulty: 3
target_minutes: 7
answer_value: 2.7001380920410156
answer_expr: "sum_{k=1..10} C(2k,k)/4^k"
status: draft
---

## Đề

Bước đi ngẫu nhiên đối xứng $\pm1$ xuất phát từ 0. Kỳ vọng số lần nó *đang ở* vị trí 0 tại các thời điểm
$1,2,\dots,20$?

## Gợi ý

Biến chỉ thị cho từng thời điểm: chỉ các thời điểm chẵn mới có thể ở 0.

## Lời giải

$P(S_{2k}=0)=\binom{2k}{k}/4^k$. $E=\sum_{k=1}^{10}\binom{2k}{k}4^{-k}\approx 2{,}7001$ (tính từng số hạng: $0{,}5;\ 0{,}375;\ 0{,}3125;\ 0{,}2734;\ \dots$).
