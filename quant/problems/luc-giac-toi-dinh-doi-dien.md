---
title: "Lục giác: tới đỉnh đối diện"
topic: markov-chain
difficulty: 4
target_minutes: 7
answer_value: 9.0
answer_expr: "9"
status: draft
---

## Đề

Sáu đỉnh xếp thành vòng (lục giác). Mỗi bước hạt sang một trong hai đỉnh kề với xác suất bằng nhau. Xuất phát từ một
đỉnh, kỳ vọng số bước tới lần đầu chạm *đỉnh đối diện*?

## Gợi ý

Đây chính là bước đi đối xứng trên $\{0,\dots,3\}$ với hai biên hấp thụ: khoảng cách tới đỉnh đối diện từ 3 về 0.

## Lời giải

Đặt vị trí là khoảng cách tới đỉnh đối diện: nó chạy trên $\{0,\dots,6\}$, xuất phát từ 3, hấp thụ ở 0 và 6. Thời gian
thoát $E[T]=a\cdot b=3\cdot3=9$.
