---
term: Multi-query attention (MQA)
aliases: [MQA, multi query attention]
definition: "Biến thể attention dùng chung một cặp key/value cho mọi query-head, làm các tensor K/V nhỏ đi nhiều và giảm chi phí băng thông khi giải mã tăng dần."
tags: [attention, kv-cache, architecture]
sources:
  - title: "Fast Transformer Decoding: One Write-Head is All You Need"
    url: "https://arxiv.org/abs/1911.02150"
    kind: paper
    published: 2019-11-06
related_lessons: [ai-ml-foundations/attention-variants-mha-mqa-gqa-mla]
---

Có thể giảm chất lượng so với MHA; GQA là điểm giữa.
