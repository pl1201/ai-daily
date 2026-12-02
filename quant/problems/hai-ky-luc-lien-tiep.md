---
title: "Đỉnh mới ở phiên 6 nhưng không ở phiên 5"
topic: order-statistics
difficulty: 4
target_minutes: 7
answer_value: 0.13333333333333333
answer_expr: "2/15"
status: draft
---

## Đề

Giá đóng cửa của 6 phiên là các biến liên tục độc lập, cùng phân phối. Xác suất phiên 6 lập đỉnh mới (cao hơn cả 5
phiên trước) *nhưng* phiên 5 không phải đỉnh mới (không cao hơn cả 4 phiên trước)?

## Gợi ý

Các biến cố "phiên $k$ là đỉnh mới" độc lập với nhau, mỗi biến cố có xác suất $1/k$.

## Lời giải

$P = P(\text{phiên 6 đỉnh})\cdot P(\text{phiên 5 không đỉnh}) = \tfrac16\cdot\tfrac45=\tfrac2{15}\approx 0{,}133$.
Tính độc lập: hạng tương đối của phiên $k$ trong $k$ phiên đầu đều như nhau và độc lập với hạng các phiên trước.
