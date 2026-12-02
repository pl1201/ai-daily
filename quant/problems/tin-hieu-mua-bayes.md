---
title: "Chỉ báo mua và chế độ thị trường"
topic: conditional-bayes
difficulty: 2
target_minutes: 4
answer_value: 0.5783132530120482
answer_expr: "48/83"
status: draft
---

## Đề

Thị trường chỉ có hai chế độ: *tăng* (xác suất tiên nghiệm 30%) và *khác* (70%). Chỉ báo mua bật tín hiệu với
xác suất 80% khi chế độ là tăng và 25% khi là chế độ khác. Sáng nay chỉ báo bật tín hiệu mua. Xác suất chế độ
hiện tại là *tăng*?

## Gợi ý

Viết xác suất của hai đường dẫn tới tín hiệu mua, rồi lấy tỉ lệ của đường dẫn qua chế độ tăng.

## Lời giải

$P(\text{tăng}\mid\text{mua}) = \dfrac{0{,}3\cdot 0{,}8}{0{,}3\cdot 0{,}8 + 0{,}7\cdot 0{,}25} = \dfrac{0{,}24}{0{,}415} = \dfrac{48}{83}\approx 0{,}578$.

Dù chỉ báo khá nhạy, tiên nghiệm 30% vẫn kéo xác suất hậu nghiệm xuống chưa tới 58%.
