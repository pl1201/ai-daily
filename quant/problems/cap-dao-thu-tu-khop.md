---
title: "Số cặp đảo thứ tự khớp lệnh"
topic: indicator-expectation
difficulty: 2
target_minutes: 4
answer_value: 22.5
answer_expr: "45/2"
status: draft
---

## Đề

Mười lệnh đánh số $1,\dots,10$ được khớp theo một thứ tự ngẫu nhiên đều (mọi hoán vị có xác suất như nhau). Một
cặp $(i,j)$ với $i<j$ gọi là *đảo* nếu lệnh $j$ khớp trước lệnh $i$. Kỳ vọng số cặp đảo?

## Gợi ý

Đặt biến chỉ thị cho từng cặp. Mỗi cặp đảo với xác suất bao nhiêu? Rồi cộng kỳ vọng.

## Lời giải

Với một cặp bất kỳ, hai thứ tự đối xứng nhau nên $P(\text{đảo})=\tfrac12$. Có $\binom{10}{2}=45$ cặp,
$E = 45/2 = 22{,}5$. Không cần biết các biến chỉ thị phụ thuộc nhau thế nào vì kỳ vọng cộng tính.
