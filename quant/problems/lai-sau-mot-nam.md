---
title: "Chiến lược Sharpe 1 có lãi sau một năm"
topic: statistics
difficulty: 3
target_minutes: 6
answer_value: 0.8413447460685428
answer_expr: "Phi(1)"
status: draft
---

## Đề

Một chiến lược có Sharpe thật (năm hóa) bằng 1. Lợi nhuận mỗi ngày độc lập, phân phối chuẩn; một năm có 252 phiên.
Xác suất tổng lợi nhuận sau 252 phiên dương?

## Gợi ý

Tổng của 252 biến chuẩn độc lập cũng chuẩn. Tính trung bình và độ lệch chuẩn của tổng theo Sharpe năm.

## Lời giải

Sharpe năm $=\mu_{\text{năm}}/\sigma_{\text{năm}}=1$ nên tổng lợi nhuận một năm có trung bình bằng độ lệch chuẩn. $P(\text{tổng}>0)=\Phi(1)\approx0{,}841$.
Nghĩa là ngay cả chiến lược Sharpe 1 vẫn lỗ trong khoảng 16% số năm.
