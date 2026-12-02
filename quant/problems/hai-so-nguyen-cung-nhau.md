---
title: "Hai số nguyên nguyên tố cùng nhau"
topic: brainteaser
difficulty: 3
target_minutes: 7
answer_value: 0.6166666666666667
answer_expr: "555/900"
status: draft
---

## Đề

Chọn độc lập hai số nguyên đều trong $\{1,2,\dots,30\}$ (có thể trùng nhau). Xác suất chúng nguyên tố cùng nhau
(ước chung lớn nhất bằng 1)?

## Gợi ý

Đếm bù theo ước nguyên tố chung, hoặc dùng hàm Euler: số cặp $(a,b)$ với $\gcd=1$ bằng $2\sum_{k\le30}\varphi(k)-1$.

## Lời giải

Số cặp có thứ tự $(a,b)$ với $\gcd(a,b)=1$ là $2\sum_{k=1}^{30}\varphi(k)-1 = 555$ (trừ cặp $(1,1)$ bị đếm hai lần).
Xác suất $=\tfrac{555}{900}\approx 0.6167$, gần với giới hạn $6/\pi^2\approx0{,}608$ khi phạm vi tăng.
