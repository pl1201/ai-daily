---
title: "Chờ mẫu H-T-H"
topic: martingale
difficulty: 4
target_minutes: 8
answer_value: 10.0
answer_expr: "10"
status: draft
---

## Đề

Tung liên tiếp một đồng xu cân đối. Kỳ vọng số lần tung cho tới khi lần đầu xuất hiện dãy liền nhau
*ngửa-sấp-ngửa* (HTH)?

## Gợi ý

Mô hình sòng bạc của Conway: mỗi lần tung có một con bạc mới đặt cược đúng vào việc dãy bắt đầu từ lần đó. Tổng tiền thắng chỉ đến từ các tiền tố của HTH trùng với hậu tố của HTH.

## Lời giải

Các tiền tố của HTH cũng là hậu tố của nó: độ dài 3 (cả dãy) và độ dài 1 (chữ H). Mỗi cái đóng góp $2^{\text{độ dài}}$:
$E[T]=2^3+2^1=10$. So sánh: HHT chỉ có tiền tố độ dài 3 nên $E=8$; HH có $2^2+2^1=6$.
