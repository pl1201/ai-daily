---
title: "Bình Pólya sau tám lượt"
topic: martingale
difficulty: 4
target_minutes: 8
answer_value: 0.1111111111111111
answer_expr: "1/9"
status: draft
---

## Đề

Bình ban đầu có 1 bi đỏ và 1 bi xanh. Mỗi lượt bạn rút ngẫu nhiên một bi, xem màu, trả lại và *thêm một bi cùng
màu* vào bình. Sau 8 lượt, xác suất đúng 4 lượt rút được bi đỏ?

## Gợi ý

Tỉ lệ bi đỏ là một martingale. Thử tính xác suất cho số lượt rút đỏ nhỏ ($n=1,2,3$) và tìm quy luật.

## Lời giải

Với bình Pólya bắt đầu $(1,1)$, số lần rút đỏ sau $n$ lượt phân phối *đều* trên $\{0,1,\dots,n\}$.
Với $n=8$: $P(\text{đúng 4})=\tfrac19\approx 0{,}111$. (Chứng minh: xác suất một dãy cụ thể có $k$ đỏ là $\tfrac{k!\,(n-k)!}{(n+1)!}$, nhân với $\binom nk$ cách xếp.)
