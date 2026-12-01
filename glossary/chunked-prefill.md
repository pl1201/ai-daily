---
term: Chunked prefill
aliases: [prefill theo khối]
definition: "Chia bước prefill (xử lý prompt) thành các khối nhỏ trộn với các bước decode đang chạy, tránh prompt dài làm khựng các yêu cầu khác."
tags: [serving, latency, scheduling]
sources:
  - title: "Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve"
    url: "https://arxiv.org/abs/2403.02310"
    kind: paper
    published: 2024-03-04
  - title: "vLLM documentation"
    url: "https://docs.vllm.ai/en/latest/"
    kind: official
related_lessons: [inference-optimization/continuous-batching-and-throughput]
---

Được Sarathi-Serve đề xuất cùng lịch 'stall-free'.
