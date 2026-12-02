---
title: "Thời gian chờ lâu nhất trong bốn"
topic: order-statistics
difficulty: 3
target_minutes: 6
answer_value: 2.0833333333333335
answer_expr: "25/12"
status: draft
---

## Đề

Bốn lệnh có thời gian chờ khớp độc lập, cùng phân phối mũ với kỳ vọng 1 giây. Kỳ vọng thời gian chờ của lệnh khớp
*chậm nhất*?

## Gợi ý

Chia thời gian theo lúc mỗi lệnh khớp xong: khoảng giữa các lần khớp liên tiếp cũng là biến mũ nhờ tính không nhớ.

## Lời giải

Lệnh khớp đầu tiên sau $\text{Exp}(4)$, lệnh kế sau thêm $\text{Exp}(3)$, rồi $\text{Exp}(2)$, $\text{Exp}(1)$. $E=\tfrac14+\tfrac13+\tfrac12+1=\tfrac{25}{12}\approx 2{,}083$.
