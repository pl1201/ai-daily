---
title: "Vỡ nợ trong ba kỳ"
topic: markov-chain
difficulty: 3
target_minutes: 7
answer_value: 0.07596
answer_expr: "1899/25000"
status: draft
---

## Đề

Một khoản vay có hạng A hoặc B, và trạng thái hấp thụ *vỡ nợ* (D). Mỗi kỳ chuyển hạng theo xác suất: từ A: giữ A
$0{,}90$, xuống B $0{,}08$, vỡ nợ $0{,}02$. Từ B: lên A $0{,}10$, giữ B $0{,}80$, vỡ nợ $0{,}10$. Khoản vay hiện hạng A.
Xác suất vỡ nợ trong vòng 3 kỳ?

## Gợi ý

Theo dõi phân phối trên $(A,B,D)$ từng kỳ: phần xác suất ở D chỉ tích lũy, không bao giờ rời đi.

## Lời giải

Kỳ 1: $(0{,}90;\ 0{,}08;\ 0{,}02)$. Kỳ 2: $A=0{,}818$, $B=0{,}136$, $D=0{,}0460$... Tiếp tục tới kỳ 3 được
$P(D)=1899/25000\approx 0.07596$.
