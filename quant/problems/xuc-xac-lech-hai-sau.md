---
title: "Xúc xắc lệch trong túi"
topic: conditional-bayes
difficulty: 2
target_minutes: 5
answer_value: 0.9
answer_expr: "9/10"
status: draft
---

## Đề

Trong túi có hai xúc xắc: một cân đối, một bị lệch với $P(6)=\tfrac12$ và mỗi mặt còn lại xác suất $\tfrac1{10}$.
Rút ngẫu nhiên một xúc xắc (không nhìn), tung hai lần được hai lần mặt 6. Xác suất xúc xắc đó là xúc xắc lệch?

## Gợi ý

Hai lần 6 với xúc xắc lệch có xác suất $\tfrac14$, với xúc xắc cân đối là $\tfrac1{36}$.

## Lời giải

$P(\text{lệch}\mid 66) = \dfrac{\tfrac12\cdot\tfrac14}{\tfrac12\cdot\tfrac14+\tfrac12\cdot\tfrac1{36}} = \dfrac{1/4}{1/4+1/36} = \dfrac{9}{10}$.
