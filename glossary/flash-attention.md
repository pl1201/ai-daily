---
term: FlashAttention
aliases: [flash attention]
definition: "Thuật toán attention chính xác, nhận biết IO: chia thành khối để làm việc trong SRAM trên chip và không dựng ma trận N×N trong HBM, giảm đọc/ghi bộ nhớ."
tags: [attention, gpu, memory]
sources:
  - title: "FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness"
    url: "https://arxiv.org/abs/2205.14135"
    kind: paper
    published: 2022-05-27
  - title: "PyTorch: scaled_dot_product_attention"
    url: "https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html"
    kind: official
related_lessons: [inference-optimization/flash-attention-io-awareness]
---

Kết quả chính xác, không xấp xỉ.
