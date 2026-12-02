---
title: "Chuỗi năm lần ngửa"
topic: markov-chain
difficulty: 4
target_minutes: 8
answer_value: 62.0
answer_expr: "62"
status: draft
---

## Đề

Tung liên tiếp một đồng xu cân đối. Kỳ vọng số lần tung cho tới khi lần đầu có 5 lần ngửa *liên tiếp*?

## Gợi ý

Lập chuỗi Markov theo độ dài chuỗi ngửa hiện tại ($0,1,\dots,5$) và viết phương trình kỳ vọng.

## Lời giải

Gọi $E_k$ là kỳ vọng khi đang có $k$ lần ngửa liên tiếp. $E_k=1+\tfrac12E_{k+1}+\tfrac12E_0$, $E_5=0$.
Kết quả $E_0=2^{6}-2=62$ (tổng quát $2^{n+1}-2$).
