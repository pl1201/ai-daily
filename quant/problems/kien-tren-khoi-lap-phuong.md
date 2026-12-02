---
title: "Kiến bò trên khối lập phương"
topic: brainteaser
difficulty: 4
target_minutes: 8
answer_value: 10.0
answer_expr: "10"
status: draft
---

## Đề

Một con kiến ở một đỉnh của khối lập phương. Mỗi giây nó bò dọc một trong ba cạnh xuất phát từ đỉnh hiện tại, chọn đều.
Kỳ vọng số giây để tới lần đầu *đỉnh đối diện chéo* (xa nhất)?

## Gợi ý

Gom các đỉnh theo khoảng cách (số cạnh) tới đỉnh đích: 0, 1, 2, 3. Chuỗi trên khoảng cách chỉ có 4 trạng thái.

## Lời giải

Gọi $E_d$ là kỳ vọng khi cách đích $d$ cạnh. $E_0=0$. $E_3=1+E_2$; $E_2=1+\tfrac13E_3+\tfrac23E_1$;
$E_1=1+\tfrac23E_2+\tfrac13E_0$. Giải ra $E_3=10$.
