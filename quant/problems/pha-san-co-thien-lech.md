---
title: "Phá sản với xác suất thắng 45%"
topic: random-walk
difficulty: 3
target_minutes: 7
answer_value: 0.2682825988187187
answer_expr: "1/(1+(11/9)^5)"
status: draft
---

## Đề

Bạn có 5 đơn vị vốn và chơi các ván độc lập; mỗi ván thắng 1 đơn vị với xác suất $0{,}45$, thua 1 đơn vị với xác
suất $0{,}55$. Bạn dừng khi đạt 10 đơn vị hoặc hết sạch vốn. Xác suất đạt 10 trước khi hết vốn?

## Gợi ý

Dùng công thức người chơi phá sản với $r=q/p$, hoặc tìm hàm $h(x)=r^x$ làm martingale.

## Lời giải

Với $r=q/p=\tfrac{11}{9}$, $P(\text{đạt }N\text{ từ }i)=\dfrac{1-r^i}{1-r^N}$. Với $i=5$, $N=10$:
$\dfrac{1-r^5}{1-r^{10}}=\dfrac1{1+r^5}\approx 0{,}271$. Lợi thế nhà cái 10% mỗi ván biến thế cân bằng $50\%$ thành chưa đầy $27\%$.
