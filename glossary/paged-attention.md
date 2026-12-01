---
term: PagedAttention
aliases: [paged attention]
definition: "Thuật toán attention quản lý KV cache theo các khối kích thước cố định ánh xạ qua bảng khối (như phân trang bộ nhớ ảo), giảm phân mảnh và cho phép chia sẻ khối giữa các yêu cầu."
tags: [inference, kv-cache, serving]
sources:
  - title: "Efficient Memory Management for Large Language Model Serving with PagedAttention"
    url: "https://arxiv.org/abs/2309.06180"
    kind: paper
    published: 2023-09-12
  - title: "vLLM documentation"
    url: "https://docs.vllm.ai/en/latest/"
    kind: official
related_lessons: [inference-optimization/kv-cache-and-paged-attention]
---

Là nền tảng của vLLM; theo abstract của paper, đạt gần như không lãng phí KV cache.
