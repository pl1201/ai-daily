---
title: "Bình phương của giá trị lớn nhất"
topic: statistics
difficulty: 4
target_minutes: 7
answer_value: 102.85714285714286
answer_expr: "720/7"
status: draft
---

## Đề

Lấy 5 điểm độc lập, đều trên $[0,12]$ và gọi $M$ là điểm lớn nhất (người ta hay dùng $M$ để ước lượng cận trên 12).
Tính $E[M^2]$.

## Gợi ý

Hàm mật độ của $M/12$ với $n$ điểm đều là $n x^{n-1}$ trên $[0,1]$.

## Lời giải

$E[M^2]=144\int_0^1 x^2\cdot5x^4\,dx=144\cdot\tfrac57=\tfrac{720}{7}\approx 102{,}86$. Từ đó
$\mathrm{Var}(M)=\tfrac{720}{7}-10^2=\tfrac{20}{7}$, vì $E[M]=12\cdot\tfrac56=10$.
