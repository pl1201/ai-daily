---
title: "Thời gian tới trạng thái hấp thụ"
topic: markov-chain
difficulty: 3
target_minutes: 6
answer_value: 8.0
answer_expr: "8"
status: draft
---

## Đề

Chuỗi Markov có 3 trạng thái, trạng thái 3 là hấp thụ. Từ 1: ở lại 1 với xác suất $0{,}5$, sang 2 với xác suất $0{,}5$.
Từ 2: về 1 với xác suất $0{,}25$, ở lại 2 với xác suất $0{,}5$, sang 3 với xác suất $0{,}25$. Xuất phát từ 1, kỳ vọng
số bước tới trạng thái 3?

## Gợi ý

Gọi $E_i$ là kỳ vọng số bước từ trạng thái $i$ và viết phương trình theo bước đầu tiên.

## Lời giải

$E_1=1+0{,}5E_1+0{,}5E_2$ và $E_2=1+0{,}25E_1+0{,}5E_2$. Từ phương trình thứ hai $E_2=2+0{,}5E_1$; thế vào
phương trình đầu: $0{,}5E_1=1+0{,}5(2+0{,}5E_1)$ nên $0{,}25E_1=2$, $E_1=8$.
