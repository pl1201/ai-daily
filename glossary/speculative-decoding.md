---
term: Speculative decoding
aliases: [giải mã suy đoán, speculative sampling]
definition: "Kỹ thuật tăng tốc giải mã: mô hình nháp rẻ đề xuất nhiều token, mô hình đích kiểm chứng song song trong một lần chạy và nhận hoặc từ chối, giữ nguyên phân phối đầu ra."
tags: [inference, latency, decoding]
sources:
  - title: "Fast Inference from Transformers via Speculative Decoding"
    url: "https://arxiv.org/abs/2211.17192"
    kind: paper
    published: 2022-11-30
  - title: "vLLM documentation"
    url: "https://docs.vllm.ai/en/latest/"
    kind: official
related_lessons: [inference-optimization/speculative-decoding]
---

Hiệu quả nhất khi decode bị chặn bởi băng thông (batch nhỏ) và mô hình nháp có tỉ lệ được nhận cao.
