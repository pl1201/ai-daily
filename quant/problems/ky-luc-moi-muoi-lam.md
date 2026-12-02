---
title: "Số lần lập đỉnh mới"
topic: indicator-expectation
difficulty: 3
target_minutes: 5
answer_value: 3.3182289932289932
answer_expr: "1+1/2+...+1/15"
status: draft
---

## Đề

Giá đóng cửa của 15 phiên là các biến liên tục độc lập, cùng phân phối. Phiên $k$ là *đỉnh mới* nếu giá cao hơn mọi
phiên trước đó (phiên đầu tiên luôn tính). Kỳ vọng số đỉnh mới?

## Gợi ý

Phiên $k$ là đỉnh mới khi nó lớn nhất trong $k$ phiên đầu. Xác suất đó là bao nhiêu?

## Lời giải

Trong $k$ giá đầu, giá lớn nhất rơi vào phiên $k$ với xác suất $1/k$. $E = H_{15} = 1+\tfrac12+\dots+\tfrac1{15}\approx 3{,}32$.
