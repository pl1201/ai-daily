---
title: "HHT trước THH"
topic: martingale
difficulty: 5
target_minutes: 10
answer_value: 0.25
answer_expr: "1/4"
status: draft
---

## Đề

Tung liên tiếp một đồng xu cân đối. Xác suất dãy *ngửa-ngửa-sấp* (HHT) xuất hiện trước dãy *sấp-ngửa-ngửa* (THH)?

## Gợi ý

Dùng công thức Conway: so sánh độ chồng lặp của hai dãy (mỗi dãy với chính nó và với dãy kia), tính theo lũy thừa của 2.

## Lời giải

Gọi $A=$ HHT, $B=$ THH. Độ chồng lặp $AA=2^3=8$, $BB=2^3=8$, $AB=2^1=2$ (hậu tố T của $A$ trùng tiền tố T của $B$),
$BA=2^2+2^1=6$ (hậu tố HH và H của $B$ trùng tiền tố của $A$). Công thức Conway:
$P(A\text{ trước }B)=\dfrac{BB-BA}{(BB-BA)+(AA-AB)}=\dfrac{2}{2+6}=\dfrac14$. THH thắng với xác suất $\tfrac34$.
