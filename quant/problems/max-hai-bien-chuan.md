---
title: "Lớn hơn của hai biến chuẩn"
topic: order-statistics
difficulty: 3
target_minutes: 6
answer_value: 0.5641895835477563
answer_expr: "1/sqrt(pi)"
status: draft
---

## Đề

$X,Y$ độc lập, cùng phân phối chuẩn tắc $N(0,1)$. Tính $E[\max(X,Y)]$.

## Gợi ý

Dùng $\max(X,Y)=\tfrac{X+Y}{2}+\tfrac{|X-Y|}{2}$.

## Lời giải

$E[X+Y]=0$. $X-Y\sim N(0,2)$ nên $E|X-Y|=\sqrt2\cdot\sqrt{2/\pi}=2/\sqrt\pi$. Vậy $E[\max]=\tfrac12\cdot\tfrac2{\sqrt\pi}=\tfrac1{\sqrt\pi}\approx 0{,}564$.
