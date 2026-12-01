---
term: Loss scaling
aliases: [co giãn loss, gradient scaling]
definition: "Kỹ thuật huấn luyện fp16: nhân loss với một hệ số trước backward để gradient nhỏ không bị làm tròn về 0, rồi chia lại gradient trước khi cập nhật trọng số."
tags: [training, precision, fp16]
sources:
  - title: "Mixed Precision Training"
    url: "https://arxiv.org/abs/1710.03740"
    kind: paper
    published: 2017-10-10
  - title: "PyTorch: Automatic Mixed Precision package (torch.amp)"
    url: "https://docs.pytorch.org/docs/stable/amp.html"
    kind: official
related_lessons: [ai-ml-foundations/mixed-precision-and-numerics]
---

Xem bài học liên quan để biết cơ chế và ví dụ chạy được.
