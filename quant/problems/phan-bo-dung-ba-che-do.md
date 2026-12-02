---
title: "Phân phối dừng của ba chế độ"
topic: markov-chain
difficulty: 3
target_minutes: 8
answer_value: 0.5357142857142857
answer_expr: "15/28"
status: draft
---

## Đề

Thị trường chuyển giữa ba chế độ mỗi ngày theo ma trận (hàng = chế độ hôm nay, cột = chế độ ngày mai):

| | Tăng | Giảm | Đi ngang |
| --- | --- | --- | --- |
| Tăng | 0,8 | 0,1 | 0,1 |
| Giảm | 0,2 | 0,7 | 0,1 |
| Đi ngang | 0,3 | 0,3 | 0,4 |

Về lâu dài, tỉ lệ số ngày ở chế độ *Tăng*?

## Gợi ý

Giải $\pi P=\pi$ cùng $\sum\pi_i=1$. Dùng cân bằng chi tiết cho dòng vào và ra của từng trạng thái.

## Lời giải

Gọi $a,b,c$ là xác suất dừng của Tăng, Giảm, Đi ngang. Các phương trình dòng vào = dòng ra:
$0{,}2a = 0{,}2b+0{,}3c$ (với Tăng) và $0{,}3b = 0{,}1a + 0{,}3c$ (với Giảm), cùng $a+b+c=1$.
Giải ra $a=15/28\approx 0.5357$, $b=9/28$, $c=1/7$.
