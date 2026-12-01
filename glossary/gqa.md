---
term: Grouped-query attention (GQA)
aliases: [GQA, grouped query attention]
definition: "Biến thể attention trong đó nhiều query-head dùng chung một kv-head (số kv-head nằm giữa 1 và số query-head), giảm KV cache với chất lượng gần multi-head attention."
tags: [attention, kv-cache, architecture]
sources:
  - title: "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints"
    url: "https://arxiv.org/abs/2305.13245"
    kind: paper
    published: 2023-05-22
related_lessons: [ai-ml-foundations/attention-variants-mha-mqa-gqa-mla, inference-optimization/kv-cache-and-paged-attention]
---

Số kv-head là tham số `num_key_value_heads` trong cấu hình nhiều mô hình mở.
