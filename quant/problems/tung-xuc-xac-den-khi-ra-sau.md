---
title: "Chẵn cho tới khi ra 6"
topic: brainteaser
difficulty: 4
target_minutes: 7
answer_value: 1.5
answer_expr: "3/2"
status: draft
---

## Đề

Tung một xúc xắc cân đối cho tới khi lần đầu ra mặt 6. Xét riêng những lần mà *mọi lần tung trước đó đều ra số chẵn*
(2 hoặc 4). Trong những lần như vậy, kỳ vọng tổng số lần tung?

## Gợi ý

Điều kiện hóa: chỉ giữ các dãy dạng (chẵn không phải 6)$^{k-1}$ rồi 6. Phân phối của $k$ sau điều kiện là gì?

## Lời giải

$P(k\text{ lần, đạt điều kiện})=(\tfrac13)^{k-1}\tfrac16$. Sau khi chuẩn hóa, $k$ có phân phối hình học với xác suất
dừng $\tfrac23$ mỗi lần: $E[k]=\tfrac1{2/3}=\tfrac32$.
