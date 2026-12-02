---
title: "Sức mạnh kiểm định sau Bonferroni"
topic: statistics
difficulty: 4
target_minutes: 8
answer_value: 0.5765072961865918
answer_expr: "Phi(3-2.807)+Phi(-3-2.807)"
status: draft
---

## Đề

Bạn kiểm định 10 giả thuyết bằng Bonferroni: mỗi kiểm định hai phía dùng mức $0{,}05/10=0{,}005$, tức ngưỡng $|z|>2{,}807$.
Một tín hiệu thật có thống kê $z\sim N(3,1)$ (trung bình 3, phương sai 1). Xác suất tín hiệu này vượt ngưỡng?

## Gợi ý

Biểu diễn bằng hàm phân phối chuẩn tắc $\Phi$: hai đuôi $z>2{,}807$ và $z<-2{,}807$.

## Lời giải

$P=P(z>2{,}807)+P(z<-2{,}807)=\Phi(3-2{,}807)+\Phi(-3-2{,}807)\approx\Phi(0{,}193)+\Phi(-5{,}81)\approx 0.5765$.
Tín hiệu mạnh ($z$ trung bình 3) vẫn bị bỏ lỡ gần 42% số lần sau khi hiệu chỉnh.
