---
title: "Số lần ghé trạng thái 2 trước khi hấp thụ"
topic: markov-chain
difficulty: 5
target_minutes: 10
answer_value: 1.25
answer_expr: "5/4"
status: draft
---

## Đề

Chuỗi có hai trạng thái *tạm thời* 1, 2 và một trạng thái hấp thụ. Từ 1: ở lại 1 với xác suất $0{,}5$, sang 2 với xác
suất $0{,}3$, còn lại ($0{,}2$) bị hấp thụ. Từ 2: sang 1 với xác suất $0{,}2$, ở lại 2 với xác suất $0{,}4$, còn lại
($0{,}4$) bị hấp thụ. Xuất phát từ 1, kỳ vọng số lần chuỗi *ở trạng thái 2* trước khi bị hấp thụ?

## Gợi ý

Ma trận cơ bản $N=(I-Q)^{-1}$ với $Q$ là khối chuyển giữa các trạng thái tạm thời; $N_{ij}$ là kỳ vọng số lần ở $j$ khi xuất phát từ $i$.

## Lời giải

$Q=\begin{pmatrix}0{,}5&0{,}3\\0{,}2&0{,}4\end{pmatrix}$, $I-Q=\begin{pmatrix}0{,}5&-0{,}3\\-0{,}2&0{,}6\end{pmatrix}$,
định thức $0{,}24$. $N=\tfrac1{0{,}24}\begin{pmatrix}0{,}6&0{,}3\\0{,}2&0{,}5\end{pmatrix}$, nên $N_{12}=\tfrac{0{,}3}{0{,}24}=1{,}25$.
