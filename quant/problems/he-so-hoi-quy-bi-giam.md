---
title: "Hệ số hồi quy bị giảm do nhiễu"
topic: statistics
difficulty: 5
target_minutes: 10
answer_value: 1.0
answer_expr: "1"
status: draft
---

## Đề

Tín hiệu thật $X\sim N(0,1)$ và lợi nhuận $y=2X+\varepsilon$ với $\varepsilon\sim N(0,1)$ độc lập. Bạn chỉ quan sát tín
hiệu có nhiễu $X^*=X+\eta$ với $\eta\sim N(0,1)$ độc lập. Hệ số góc kỳ vọng khi hồi quy OLS $y$ theo $X^*$ (có hằng số,
mẫu 200 điểm)?

## Gợi ý

Hệ số góc tổng thể là $\mathrm{Cov}(y,X^*)/\mathrm{Var}(X^*)$. Chú ý hệ số suy giảm $\mathrm{Var}(X)/\mathrm{Var}(X^*)$.

## Lời giải

$\mathrm{Cov}(y,X^*)=2\,\mathrm{Var}(X)=2$ và $\mathrm{Var}(X^*)=2$ nên hệ số góc $=1$, *một nửa* hệ số thật 2.
Với dữ liệu chuẩn đồng thời, OLS không chệch cho hệ số góc của hồi quy $y$ theo $X^*$, nên $E[\hat\beta]=1$ với mọi cỡ mẫu.
Bài học: nhiễu trong biến giải thích kéo hệ số về 0.
