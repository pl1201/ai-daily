---
title: "Chạm đáy -3 khi có xu hướng tăng"
topic: random-walk
difficulty: 3
target_minutes: 6
answer_value: 0.2962962962962963
answer_expr: "8/27"
status: draft
---

## Đề

Một chuỗi bước độc lập, mỗi bước $+1$ với xác suất $0{,}6$ và $-1$ với xác suất $0{,}4$, xuất phát từ 0. Xác suất
chuỗi *từng* chạm mức $-3$ (ở bất kỳ thời điểm nào)?

## Gợi ý

Xác suất từng xuống một bậc là $q/p$; muốn xuống ba bậc thì phải xuống từng bậc một.

## Lời giải

$P(\text{từng chạm }-1)=q/p=\tfrac23$. Muốn tới $-3$ phải qua $-1$, $-2$ liên tiếp, mỗi lần độc lập:
$(\tfrac23)^3=\tfrac8{27}\approx 0{,}296$.
