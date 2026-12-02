---
title: "Sáu thẻ hai mặt"
topic: conditional-bayes
difficulty: 3
target_minutes: 6
answer_value: 0.8
answer_expr: "4/5"
status: draft
---

## Đề

Có 6 thẻ: 2 thẻ cả hai mặt đỏ, 1 thẻ một mặt đỏ một mặt xanh, 3 thẻ cả hai mặt xanh. Rút ngẫu nhiên một thẻ và
đặt xuống bàn với một mặt ngẫu nhiên hướng lên: bạn thấy mặt đỏ. Xác suất mặt phía dưới cũng đỏ?

## Gợi ý

Đừng đếm thẻ mà hãy đếm *mặt đỏ*: mỗi mặt đỏ có cơ hội ngửa lên như nhau.

## Lời giải

Có 5 mặt đỏ: 4 mặt thuộc hai thẻ đỏ-đỏ và 1 mặt thuộc thẻ đỏ-xanh. Mỗi mặt có cùng xác suất ngửa lên, nên
$P = 4/5$. Kiểm tra bằng công thức: $P(\text{đỏ ngửa}) = \tfrac26\cdot1+\tfrac16\cdot\tfrac12 = \tfrac5{12}$, $P(\text{đỏ-đỏ và đỏ ngửa}) = \tfrac26$, tỉ lệ $= \tfrac{4}{5}$.
