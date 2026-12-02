---
title: "Năm cánh cửa"
topic: conditional-bayes
difficulty: 3
target_minutes: 5
answer_value: 0.8
answer_expr: "4/5"
status: draft
---

## Đề

Có 5 cánh cửa, sau một cánh là phần thưởng. Bạn chọn cửa 1. Người dẫn chương trình (biết cửa nào có thưởng) mở 3
cửa trong số 4 cửa còn lại, đều trống. Bạn được phép đổi sang cửa đóng cuối cùng. Xác suất thắng nếu đổi?

## Gợi ý

Cửa 1 chỉ đúng khi bạn đoán trúng ngay từ đầu. Nếu sai, người dẫn buộc phải để lại đúng cửa có thưởng.

## Lời giải

Lúc đầu $P(\text{cửa 1 đúng})=1/5$. Nếu cửa 1 sai (xác suất $4/5$), cửa đóng còn lại chắc chắn là cửa có thưởng.
Vậy đổi sẽ thắng với xác suất $4/5$.
