---
title: "Hai mươi chiến lược vô giá trị"
topic: statistics
difficulty: 2
target_minutes: 5
answer_value: 0.6415140775914581
answer_expr: "1-0.95^20"
status: draft
---

## Đề

Bạn thử 20 chiến lược, *tất cả đều vô giá trị* (lợi nhuận kỳ vọng thật sự bằng 0), và kiểm định từng chiến lược bằng
kiểm định hai phía mức ý nghĩa 5%. Các kiểm định độc lập. Xác suất ít nhất một chiến lược tỏ ra "có ý nghĩa"?

## Gợi ý

Tính xác suất của biến cố bù: không chiến lược nào vượt ngưỡng.

## Lời giải

$P=1-0{,}95^{20}\approx 0{,}642$. Đây là lý do cần hiệu chỉnh đa kiểm định (Bonferroni, Holm, BH) khi thử nhiều ý tưởng alpha.
