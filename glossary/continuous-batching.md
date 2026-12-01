---
term: Continuous batching
aliases: [iteration-level batching, batching liên tục]
definition: "Lập lịch yêu cầu ở mỗi bước giải mã thay vì mỗi mẻ: yêu cầu xong thì rời đi, yêu cầu mới vào ngay, giúp lấp đầy GPU và tăng thông lượng."
tags: [serving, throughput, scheduling]
sources:
  - title: "vLLM documentation"
    url: "https://docs.vllm.ai/en/latest/"
    kind: official
  - title: "Efficient Memory Management for Large Language Model Serving with PagedAttention"
    url: "https://arxiv.org/abs/2309.06180"
    kind: paper
    published: 2023-09-12
related_lessons: [inference-optimization/continuous-batching-and-throughput]
---

Đối lập với batching tĩnh, nơi cả mẻ chờ yêu cầu dài nhất.
