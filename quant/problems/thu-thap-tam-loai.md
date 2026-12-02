---
title: "Sưu tập đủ 8 loại"
topic: indicator-expectation
difficulty: 3
target_minutes: 6
answer_value: 21.742857142857144
answer_expr: "8(1+1/2+...+1/8)"
status: draft
---

## Đề

Mỗi lần mua một gói, bạn nhận ngẫu nhiên đều một trong 8 loại thẻ (độc lập giữa các lần). Kỳ vọng số gói phải mua
để có đủ cả 8 loại?

## Gợi ý

Chia quá trình theo số loại đã có. Khi đã có $k$ loại, số lần chờ loại mới là biến hình học.

## Lời giải

Khi có $k$ loại, xác suất ra loại mới là $(8-k)/8$ nên chờ trung bình $8/(8-k)$ lần. Cộng lại:
$E = 8\,(1+\tfrac12+\dots+\tfrac18) \approx 21{,}74$.
