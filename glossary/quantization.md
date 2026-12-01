---
term: Quantization (lượng tử hóa)
aliases: [quantization, lượng tử hóa, quantisation]
definition: "Biểu diễn trọng số (và đôi khi kích hoạt) của mô hình bằng số nguyên ít bit, kèm scale để quy đổi ngược, nhằm giảm bộ nhớ và tăng tốc suy luận."
tags: [quantization, inference]
sources:
  - title: "Hugging Face Transformers: Quantization overview"
    url: "https://huggingface.co/docs/transformers/main/en/quantization/overview"
    kind: official
related_lessons: [inference-optimization/quantization-ptq-gptq-awq]
---

Hai họ chính: **sau huấn luyện** (PTQ: GPTQ, AWQ, làm tròn theo nhóm) và **trong huấn luyện** (QAT). Phần lớn người dùng mô hình mở dùng PTQ vì không cần huấn luyện lại.
